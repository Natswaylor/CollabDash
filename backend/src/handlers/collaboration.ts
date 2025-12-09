import { Socket, Server as SocketIOServer } from 'socket.io';
import { pgPool, redisClient } from '../index';

export interface CollaborationEvent {
  dashboardId: string;
  userId: string;
  type: 'comment' | 'annotation' | 'edit' | 'cursor';
  data: any;
  timestamp: string;
}

export const collaborationHandler = (socket: Socket, io: SocketIOServer) => {
  // User joins a dashboard room
  socket.on('join_dashboard', async (data: { dashboardId: string; userId: string; userName: string }) => {
    const { dashboardId, userId, userName } = data;
    const room = `dashboard:${dashboardId}`;

    socket.join(room);

    // Notify others that a user joined
    io.to(room).emit('user_joined', {
      userId,
      userName,
      timestamp: new Date().toISOString(),
    });

    // Store active user session
    await redisClient.hSet(`dashboard:${dashboardId}:users`, userId, JSON.stringify({
      socketId: socket.id,
      userName,
      joinedAt: new Date().toISOString(),
    }));
  });

  // Handle real-time comments
  socket.on('add_comment', async (comment: { dashboardId: string; userId: string; text: string; x: number; y: number }) => {
    const { dashboardId, userId, text, x, y } = comment;
    const room = `dashboard:${dashboardId}`;

    const event: CollaborationEvent = {
      dashboardId,
      userId,
      type: 'comment',
      data: { text, x, y },
      timestamp: new Date().toISOString(),
    };

    // Store comment in database
    await pgPool.query(
      `INSERT INTO dashboard_comments (dashboard_id, user_id, content, position_x, position_y, created_at)
       VALUES ($1, $2, $3, $4, $5, NOW())`,
      [dashboardId, userId, text, x, y]
    );

    // Broadcast to all users in the room
    io.to(room).emit('comment_added', event);
  });

  // Handle chart annotations
  socket.on('add_annotation', async (annotation: { dashboardId: string; userId: string; chartId: string; text: string }) => {
    const { dashboardId, userId, chartId, text } = annotation;
    const room = `dashboard:${dashboardId}`;

    const event: CollaborationEvent = {
      dashboardId,
      userId,
      type: 'annotation',
      data: { chartId, text },
      timestamp: new Date().toISOString(),
    };

    // Store annotation
    await pgPool.query(
      `INSERT INTO chart_annotations (dashboard_id, chart_id, user_id, content, created_at)
       VALUES ($1, $2, $3, $4, NOW())`,
      [dashboardId, chartId, userId, text]
    );

    io.to(room).emit('annotation_added', event);
  });

  // Handle dashboard edits (live editing)
  socket.on('edit_dashboard', async (edit: { dashboardId: string; userId: string; config: any }) => {
    const { dashboardId, userId, config } = edit;
    const room = `dashboard:${dashboardId}`;

    const event: CollaborationEvent = {
      dashboardId,
      userId,
      type: 'edit',
      data: config,
      timestamp: new Date().toISOString(),
    };

    // Broadcast to all users in the room (but not back to sender)
    socket.to(room).emit('dashboard_updated', event);

    // Cache latest config in Redis for quick access
    await redisClient.setEx(`dashboard:${dashboardId}:config`, 3600, JSON.stringify(config));
  });

  // Handle cursor position tracking
  socket.on('cursor_move', async (data: { dashboardId: string; userId: string; x: number; y: number }) => {
    const { dashboardId, userId, x, y } = data;
    const room = `dashboard:${dashboardId}`;

    socket.to(room).emit('cursor_moved', {
      userId,
      x,
      y,
      timestamp: new Date().toISOString(),
    });
  });

  // User leaves dashboard
  socket.on('leave_dashboard', async (data: { dashboardId: string; userId: string }) => {
    const { dashboardId, userId } = data;
    const room = `dashboard:${dashboardId}`;

    socket.leave(room);
    await redisClient.hDel(`dashboard:${dashboardId}:users`, userId);

    io.to(room).emit('user_left', {
      userId,
      timestamp: new Date().toISOString(),
    });
  });

  // Handle typing indicator
  socket.on('typing', (data: { dashboardId: string; userId: string; isTyping: boolean }) => {
    const { dashboardId, userId, isTyping } = data;
    const room = `dashboard:${dashboardId}`;

    socket.to(room).emit('user_typing', { userId, isTyping });
  });
};
