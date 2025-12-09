import { Router, Response } from 'express';
import { pgPool } from '../index';
import { AuthRequest, authenticateToken } from '../middleware/auth';

export const dashboardRouter = Router();

dashboardRouter.get('/', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const result = await pgPool.query(
      `SELECT d.* FROM dashboards d
       JOIN dashboard_members dm ON d.id = dm.dashboard_id
       WHERE dm.user_id = $1 ORDER BY d.updated_at DESC`,
      [req.userId]
    );
    res.json(result.rows);
  } catch (error) {
    console.error('Error fetching dashboards:', error);
    res.status(500).json({ error: 'Failed to fetch dashboards' });
  }
});

dashboardRouter.get('/:id', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const { id } = req.params;
    
    const dashboardResult = await pgPool.query(
      `SELECT d.* FROM dashboards d
       JOIN dashboard_members dm ON d.id = dm.dashboard_id
       WHERE d.id = $1 AND dm.user_id = $2`,
      [id, req.userId]
    );

    if (dashboardResult.rows.length === 0) {
      return res.status(404).json({ error: 'Dashboard not found' });
    }

    const dashboard = dashboardResult.rows[0];
    
    const membersResult = await pgPool.query(
      `SELECT u.id, u.email, u.name, dm.role FROM users u
       JOIN dashboard_members dm ON u.id = dm.user_id
       WHERE dm.dashboard_id = $1`,
      [id]
    );

    const snapshotsResult = await pgPool.query(
      `SELECT id, created_at, created_by FROM dashboard_snapshots
       WHERE dashboard_id = $1 ORDER BY created_at DESC LIMIT 10`,
      [id]
    );

    res.json({ ...dashboard, members: membersResult.rows, snapshots: snapshotsResult.rows });
  } catch (error) {
    console.error('Error fetching dashboard:', error);
    res.status(500).json({ error: 'Failed to fetch dashboard' });
  }
});

dashboardRouter.post('/', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const { name, description } = req.body;

    if (!name) {
      return res.status(400).json({ error: 'Dashboard name is required' });
    }

    const result = await pgPool.query(
      `INSERT INTO dashboards (name, description, created_by, created_at, updated_at)
       VALUES ($1, $2, $3, NOW(), NOW())
       RETURNING id, name, description, created_by, created_at`,
      [name, description || null, req.userId]
    );

    const dashboard = result.rows[0];

    // Add creator as owner
    await pgPool.query(
      `INSERT INTO dashboard_members (dashboard_id, user_id, role, joined_at)
       VALUES ($1, $2, $3, NOW())`,
      [dashboard.id, req.userId, 'owner']
    );

    res.status(201).json(dashboard);
  } catch (error) {
    console.error('Error creating dashboard:', error);
    res.status(500).json({ error: 'Failed to create dashboard' });
  }
});

dashboardRouter.put('/:id', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const { id } = req.params;
    const { name, description, config } = req.body;

    const result = await pgPool.query(
      `UPDATE dashboards SET name = COALESCE($1, name), 
       description = COALESCE($2, description),
       config = COALESCE($3, config),
       updated_at = NOW()
       WHERE id = $1 AND created_by = $2
       RETURNING *`,
      [name || null, description || null, config ? JSON.stringify(config) : null]
    );

    if (result.rows.length === 0) {
      return res.status(404).json({ error: 'Dashboard not found or insufficient permissions' });
    }

    res.json(result.rows[0]);
  } catch (error) {
    console.error('Error updating dashboard:', error);
    res.status(500).json({ error: 'Failed to update dashboard' });
  }
});

dashboardRouter.delete('/:id', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const { id } = req.params;

    const result = await pgPool.query(
      'DELETE FROM dashboards WHERE id = $1 AND created_by = $2 RETURNING id',
      [id, req.userId]
    );

    if (result.rows.length === 0) {
      return res.status(404).json({ error: 'Dashboard not found or insufficient permissions' });
    }

    res.json({ success: true, message: 'Dashboard deleted' });
  } catch (error) {
    console.error('Error deleting dashboard:', error);
    res.status(500).json({ error: 'Failed to delete dashboard' });
  }
});

// Dashboard snapshots for versioning
dashboardRouter.post('/:id/snapshots', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const { id } = req.params;
    const { name, config } = req.body;

    const result = await pgPool.query(
      `INSERT INTO dashboard_snapshots (dashboard_id, name, config, created_by, created_at)
       VALUES ($1, $2, $3, $4, NOW())
       RETURNING *`,
      [id, name, JSON.stringify(config), req.userId]
    );

    res.status(201).json(result.rows[0]);
  } catch (error) {
    console.error('Error creating snapshot:', error);
    res.status(500).json({ error: 'Failed to create snapshot' });
  }
});

dashboardRouter.post('/:id/snapshots/:snapshotId/restore', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const { id, snapshotId } = req.params;

    const snapshotResult = await pgPool.query(
      'SELECT config FROM dashboard_snapshots WHERE id = $1 AND dashboard_id = $2',
      [snapshotId, id]
    );

    if (snapshotResult.rows.length === 0) {
      return res.status(404).json({ error: 'Snapshot not found' });
    }

    const config = snapshotResult.rows[0].config;

    await pgPool.query(
      'UPDATE dashboards SET config = $1, updated_at = NOW() WHERE id = $2',
      [config, id]
    );

    res.json({ success: true, message: 'Dashboard restored from snapshot' });
  } catch (error) {
    console.error('Error restoring snapshot:', error);
    res.status(500).json({ error: 'Failed to restore snapshot' });
  }
});
