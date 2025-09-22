import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ProgramForm = () => {
  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    code: '',
    name: '',
    description: '',
    duration_years: 1
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: name === 'duration_years' ? parseInt(value) : value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      await axios.post(`${API}/programs`, formData);
      navigate('/programs');
    } catch (error) {
      console.error('Error creating program:', error);
      setError(error.response?.data?.detail || 'Failed to create program');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Add New Program</h1>
        <p className="text-gray-600">Create a new academic program</p>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
          <p className="text-red-600">{error}</p>
        </div>
      )}

      <div className="form-container">
        <form onSubmit={handleSubmit}>
          <h2 className="form-title">Program Information</h2>
          
          <div className="form-grid">
            <div className="form-group">
              <label htmlFor="code" className="form-label">Program Code *</label>
              <input
                type="text"
                id="code"
                name="code"
                className="form-input"
                value={formData.code}
                onChange={handleChange}
                required
                disabled={loading}
                placeholder="e.g., CS, EE, ME"
                maxLength="10"
              />
              <p className="text-sm text-gray-500 mt-1">Short unique code for the program</p>
            </div>

            <div className="form-group">
              <label htmlFor="duration_years" className="form-label">Duration (Years) *</label>
              <select
                id="duration_years"
                name="duration_years"
                className="form-select"
                value={formData.duration_years}
                onChange={handleChange}
                required
                disabled={loading}
              >
                <option value={1}>1 Year</option>
                <option value={2}>2 Years</option>
                <option value={3}>3 Years</option>
                <option value={4}>4 Years</option>
                <option value={5}>5 Years</option>
                <option value={6}>6 Years</option>
              </select>
            </div>

            <div className="form-group form-group-full">
              <label htmlFor="name" className="form-label">Program Name *</label>
              <input
                type="text"
                id="name"
                name="name"
                className="form-input"
                value={formData.name}
                onChange={handleChange}
                required
                disabled={loading}
                placeholder="e.g., Bachelor of Computer Science"
              />
              <p className="text-sm text-gray-500 mt-1">Full name of the program</p>
            </div>

            <div className="form-group form-group-full">
              <label htmlFor="description" className="form-label">Description</label>
              <textarea
                id="description"
                name="description"
                className="form-textarea"
                value={formData.description}
                onChange={handleChange}
                disabled={loading}
                rows="4"
                placeholder="Brief description of the program, its objectives, and key features..."
              />
            </div>
          </div>

          <div className="form-actions">
            <Link to="/programs" className="btn-outline">
              Cancel
            </Link>
            <button
              type="submit"
              className="btn-primary"
              disabled={loading}
            >
              {loading ? (
                <>
                  <span className="loading-spinner"></span>
                  Creating...
                </>
              ) : (
                'Create Program'
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default ProgramForm;