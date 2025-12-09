import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import toast from 'react-hot-toast';
import { io, Socket } from 'socket.io-client';
import { dashboardAPI, dataAPI, insightsAPI } from '../api/endpoints';
import { useAuthStore } from '../store/authStore';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';

interface Dashboard {
  id: string;
  name: string;
  description: string;
  config: any;
  members: any[];
  snapshots: any[];
}

interface Dataset {
  id: string;
  name: string;
  row_count: number;
  status: string;
  created_at: string;
}

const DashboardDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const { user } = useAuthStore();
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [socket, setSocket] = useState<Socket | null>(null);
  const [loading, setLoading] = useState(true);
  const [comments, setComments] = useState<any[]>([]);
  const [newComment, setNewComment] = useState('');
  const [insights, setInsights] = useState<any[]>([]);

  useEffect(() => {
    fetchDashboard();
    fetchDatasets();
    setupWebSocket();

    return () => {
      if (socket) {
        socket.disconnect();
      }
    };
  }, [id]);

  const fetchDashboard = async () => {
    try {
      const response = await dashboardAPI.get(id!);
      setDashboard(response.data);
    } catch (error: any) {
      toast.error('Failed to fetch dashboard');
    } finally {
      setLoading(false);
    }
  };

  const fetchDatasets = async () => {
    try {
      const response = await dataAPI.getDatasets(id!);
      setDatasets(response.data);
    } catch (error: any) {
      console.error('Failed to fetch datasets:', error);
    }
  };

  const setupWebSocket = () => {
    const wsUrl = process.env.REACT_APP_WS_URL || 'ws://localhost:5000';
    const newSocket = io(wsUrl, {
      auth: {
        token: localStorage.getItem('token'),
      },
    });

    newSocket.on('connect', () => {
      newSocket.emit('join_dashboard', {
        dashboardId: id,
        userId: user?.id,
        userName: user?.name,
      });
    });

    newSocket.on('comment_added', (comment) => {
      setComments((prev) => [...prev, comment]);
    });

    newSocket.on('dashboard_updated', (update) => {
      console.log('Dashboard updated:', update);
    });

    setSocket(newSocket);
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    const datasetName = file.name.replace(/\.[^/.]+$/, '');

    try {
      const response = await dataAPI.upload(id!, file, datasetName);
      setDatasets([...datasets, { id: response.data.datasetId, name: response.data.name, row_count: response.data.rowCount, status: 'ready', created_at: new Date().toISOString() }]);
      toast.success('Data uploaded successfully!');

      // Fetch insights
      if (response.data.datasetId) {
        const insightsResponse = await insightsAPI.analyze(response.data.datasetId);
        setInsights(insightsResponse.data);
      }
    } catch (error: any) {
      toast.error('Failed to upload data');
    }
  };

  const handleAddComment = () => {
    if (!newComment.trim() || !socket) return;

    socket.emit('add_comment', {
      dashboardId: id,
      userId: user?.id,
      text: newComment,
      x: Math.random() * 100,
      y: Math.random() * 100,
    });

    setNewComment('');
  };

  const handleCreateSnapshot = async () => {
    try {
      await dashboardAPI.createSnapshot(id!, `Snapshot - ${new Date().toLocaleString()}`, dashboard?.config);
      toast.success('Snapshot created!');
      fetchDashboard();
    } catch (error: any) {
      toast.error('Failed to create snapshot');
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="inline-block animate-spin text-4xl">⏳</div>
          <p className="text-gray-600 mt-2">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  if (!dashboard) {
    return <div className="text-center py-12">Dashboard not found</div>;
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">{dashboard.name}</h1>
          <p className="text-gray-600">{dashboard.description}</p>
          <div className="flex gap-2 mt-4">
            <button
              onClick={handleCreateSnapshot}
              className="px-4 py-2 bg-green-600 text-white rounded-lg font-semibold hover:bg-green-700 transition"
            >
              📸 Create Snapshot
            </button>
          </div>
        </div>

        {/* Data Upload Section */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-8">
          <h2 className="text-2xl font-bold text-gray-800 mb-4">Upload Data</h2>
          <label className="flex items-center justify-center w-full px-4 py-6 border-2 border-dashed border-blue-300 rounded-lg cursor-pointer hover:border-blue-500 bg-blue-50">
            <input
              type="file"
              accept=".csv,.json"
              onChange={handleFileUpload}
              className="hidden"
            />
            <span className="text-center">
              <span className="text-4xl mb-2 block">📁</span>
              <span className="text-gray-600">Click to upload CSV or JSON file</span>
            </span>
          </label>
        </div>

        {/* Datasets Section */}
        {datasets.length > 0 && (
          <div className="bg-white rounded-lg shadow-md p-6 mb-8">
            <h2 className="text-2xl font-bold text-gray-800 mb-4">Datasets</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {datasets.map((dataset) => (
                <div key={dataset.id} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition">
                  <h3 className="font-semibold text-gray-800">{dataset.name}</h3>
                  <p className="text-sm text-gray-600">Rows: {dataset.row_count}</p>
                  <p className="text-xs text-gray-500 mt-2">
                    Uploaded: {new Date(dataset.created_at).toLocaleDateString()}
                  </p>
                  <span className={`inline-block mt-2 px-2 py-1 text-xs rounded-full ${
                    dataset.status === 'ready' ? 'bg-green-100 text-green-700' : 'bg-yellow-100 text-yellow-700'
                  }`}>
                    {dataset.status}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Insights Section */}
        {insights.length > 0 && (
          <div className="bg-white rounded-lg shadow-md p-6 mb-8">
            <h2 className="text-2xl font-bold text-gray-800 mb-4">AI Insights</h2>
            <div className="space-y-4">
              {insights.map((insight, idx) => (
                <div key={idx} className="border-l-4 border-blue-500 pl-4 py-2">
                  <p className="text-gray-800 font-semibold">{insight.type}</p>
                  <p className="text-gray-600 text-sm">{insight.description}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Comments Section */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-8">
          <h2 className="text-2xl font-bold text-gray-800 mb-4">Collaboration & Discussion</h2>
          <div className="mb-4 flex gap-2">
            <input
              type="text"
              placeholder="Add a comment..."
              value={newComment}
              onChange={(e) => setNewComment(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleAddComment()}
              className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
            />
            <button
              onClick={handleAddComment}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700"
            >
              Comment
            </button>
          </div>

          {comments.length === 0 ? (
            <p className="text-gray-600 text-center py-4">No comments yet. Start the discussion!</p>
          ) : (
            <div className="space-y-3">
              {comments.map((comment, idx) => (
                <div key={idx} className="border border-gray-200 rounded-lg p-3">
                  <p className="text-sm font-semibold text-gray-800">Anonymous</p>
                  <p className="text-gray-600">{comment.data?.text}</p>
                  <p className="text-xs text-gray-500 mt-1">{new Date(comment.timestamp).toLocaleTimeString()}</p>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Team Members */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-2xl font-bold text-gray-800 mb-4">Team Members</h2>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
            {dashboard.members.map((member) => (
              <div key={member.id} className="border border-gray-200 rounded-lg p-3">
                <p className="font-semibold text-gray-800">{member.name}</p>
                <p className="text-xs text-gray-600">{member.email}</p>
                <span className="inline-block mt-2 px-2 py-1 text-xs rounded-full bg-blue-100 text-blue-700">
                  {member.role}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default DashboardDetail;
