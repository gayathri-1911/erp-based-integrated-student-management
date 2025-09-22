import React, { useState, useEffect } from 'react';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const Dashboard = () => {
  const [stats, setStats] = useState({
    total_students: 0,
    active_students: 0,
    total_programs: 0,
    recent_admissions: 0
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API}/dashboard/stats`);
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
      setError('Failed to load dashboard statistics');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="loading-spinner"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-red-600">{error}</p>
      </div>
    );
  }

  return (
    <div>
      <div className="dashboard-header">
        <h1>Dashboard</h1>
        <p>Welcome to the Student Information System</p>
      </div>

      <div className="stats-grid">
        <div className="stat-card students">
          <div className="stat-value">{stats.total_students}</div>
          <div className="stat-label">Total Students</div>
        </div>
        
        <div className="stat-card">
          <div className="stat-value">{stats.active_students}</div>
          <div className="stat-label">Active Students</div>
        </div>
        
        <div className="stat-card programs">
          <div className="stat-value">{stats.total_programs}</div>
          <div className="stat-label">Programs</div>
        </div>
        
        <div className="stat-card admissions">
          <div className="stat-value">{stats.recent_admissions}</div>
          <div className="stat-label">Recent Admissions</div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="table-container">
          <div className="table-header">
            <h2 className="table-title">Quick Actions</h2>
          </div>
          <div className="p-6">
            <div className="space-y-3">
              <a href="/students/new" className="btn-secondary block text-center">
                Add New Student
              </a>
              <a href="/programs/new" className="btn-secondary block text-center">
                Add New Program
              </a>
              <a href="/students" className="btn-outline block text-center">
                View All Students
              </a>
            </div>
          </div>
        </div>

        <div className="table-container">
          <div className="table-header">
            <h2 className="table-title">System Status</h2>
          </div>
          <div className="p-6">
            <div className="space-y-4">
              <div className="flex justify-between items-center">
                <span className="text-gray-600">Database</span>
                <span className="status-badge status-active">Connected</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-gray-600">API Status</span>
                <span className="status-badge status-active">Online</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-gray-600">Last Backup</span>
                <span className="text-gray-600">Today</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;