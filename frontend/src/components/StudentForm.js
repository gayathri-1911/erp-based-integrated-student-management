import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const StudentForm = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const isEditing = Boolean(id);

  const [formData, setFormData] = useState({
    first_name: '',
    last_name: '',
    email: '',
    phone: '',
    date_of_birth: '',
    gender: 'male',
    address: '',
    program_id: '',
    admission_date: new Date().toISOString().split('T')[0],
    guardian: {
      name: '',
      relationship: '',
      phone: '',
      email: '',
      address: '',
      occupation: ''
    },
    emergency_contact: '',
    blood_group: '',
    medical_conditions: ''
  });

  const [programs, setPrograms] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchPrograms();
    if (isEditing) {
      fetchStudent();
    }
  }, [id]);

  const fetchPrograms = async () => {
    try {
      const response = await axios.get(`${API}/programs`);
      setPrograms(response.data);
    } catch (error) {
      console.error('Error fetching programs:', error);
    }
  };

  const fetchStudent = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API}/students/${id}`);
      const student = response.data;
      
      setFormData({
        ...student,
        date_of_birth: student.date_of_birth.split('T')[0],
        admission_date: student.admission_date.split('T')[0]
      });
    } catch (error) {
      console.error('Error fetching student:', error);
      setError('Failed to load student data');
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    
    if (name.startsWith('guardian.')) {
      const guardianField = name.split('.')[1];
      setFormData(prev => ({
        ...prev,
        guardian: {
          ...prev.guardian,
          [guardianField]: value
        }
      }));
    } else {
      setFormData(prev => ({
        ...prev,
        [name]: value
      }));
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      if (isEditing) {
        await axios.put(`${API}/students/${id}`, formData);
      } else {
        await axios.post(`${API}/students`, formData);
      }
      navigate('/students');
    } catch (error) {
      console.error('Error saving student:', error);
      setError(error.response?.data?.detail || 'Failed to save student');
    } finally {
      setLoading(false);
    }
  };

  if (loading && isEditing) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="loading-spinner"></div>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">
          {isEditing ? 'Edit Student' : 'Add New Student'}
        </h1>
        <p className="text-gray-600">
          {isEditing ? 'Update student information' : 'Fill in the student details'}
        </p>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
          <p className="text-red-600">{error}</p>
        </div>
      )}

      <div className="form-container">
        <form onSubmit={handleSubmit}>
          <h2 className="form-title">Personal Information</h2>
          
          <div className="form-grid">
            <div className="form-group">
              <label htmlFor="first_name" className="form-label">First Name *</label>
              <input
                type="text"
                id="first_name"
                name="first_name"
                className="form-input"
                value={formData.first_name}
                onChange={handleChange}
                required
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label htmlFor="last_name" className="form-label">Last Name *</label>
              <input
                type="text"
                id="last_name"
                name="last_name"
                className="form-input"
                value={formData.last_name}
                onChange={handleChange}
                required
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label htmlFor="email" className="form-label">Email *</label>
              <input
                type="email"
                id="email"
                name="email"
                className="form-input"
                value={formData.email}
                onChange={handleChange}
                required
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label htmlFor="phone" className="form-label">Phone *</label>
              <input
                type="tel"
                id="phone"
                name="phone"
                className="form-input"
                value={formData.phone}
                onChange={handleChange}
                required
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label htmlFor="date_of_birth" className="form-label">Date of Birth *</label>
              <input
                type="date"
                id="date_of_birth"
                name="date_of_birth"
                className="form-input"
                value={formData.date_of_birth}
                onChange={handleChange}
                required
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label htmlFor="gender" className="form-label">Gender *</label>
              <select
                id="gender"
                name="gender"
                className="form-select"
                value={formData.gender}
                onChange={handleChange}
                required
                disabled={loading}
              >
                <option value="male">Male</option>
                <option value="female">Female</option>
                <option value="other">Other</option>
              </select>
            </div>

            <div className="form-group form-group-full">
              <label htmlFor="address" className="form-label">Address *</label>
              <textarea
                id="address"
                name="address"
                className="form-textarea"
                value={formData.address}
                onChange={handleChange}
                required
                disabled={loading}
                rows="3"
              />
            </div>
          </div>

          <h2 className="form-title">Academic Information</h2>
          
          <div className="form-grid">
            <div className="form-group">
              <label htmlFor="program_id" className="form-label">Program *</label>
              <select
                id="program_id"
                name="program_id"
                className="form-select"
                value={formData.program_id}
                onChange={handleChange}
                required
                disabled={loading}
              >
                <option value="">Select Program</option>
                {programs.map(program => (
                  <option key={program.id} value={program.id}>
                    {program.name} ({program.code})
                  </option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="admission_date" className="form-label">Admission Date *</label>
              <input
                type="date"
                id="admission_date"
                name="admission_date"
                className="form-input"
                value={formData.admission_date}
                onChange={handleChange}
                required
                disabled={loading}
              />
            </div>
          </div>

          <h2 className="form-title">Guardian Information</h2>
          
          <div className="form-grid">
            <div className="form-group">
              <label htmlFor="guardian.name" className="form-label">Guardian Name *</label>
              <input
                type="text"
                id="guardian.name"
                name="guardian.name"
                className="form-input"
                value={formData.guardian.name}
                onChange={handleChange}
                required
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label htmlFor="guardian.relationship" className="form-label">Relationship *</label>
              <input
                type="text"
                id="guardian.relationship"
                name="guardian.relationship"
                className="form-input"
                value={formData.guardian.relationship}
                onChange={handleChange}
                required
                disabled={loading}
                placeholder="e.g., Father, Mother, Guardian"
              />
            </div>

            <div className="form-group">
              <label htmlFor="guardian.phone" className="form-label">Guardian Phone *</label>
              <input
                type="tel"
                id="guardian.phone"
                name="guardian.phone"
                className="form-input"
                value={formData.guardian.phone}
                onChange={handleChange}
                required
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label htmlFor="guardian.email" className="form-label">Guardian Email</label>
              <input
                type="email"
                id="guardian.email"
                name="guardian.email"
                className="form-input"
                value={formData.guardian.email}
                onChange={handleChange}
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label htmlFor="guardian.occupation" className="form-label">Guardian Occupation</label>
              <input
                type="text"
                id="guardian.occupation"
                name="guardian.occupation"
                className="form-input"
                value={formData.guardian.occupation}
                onChange={handleChange}
                disabled={loading}
              />
            </div>

            <div className="form-group form-group-full">
              <label htmlFor="guardian.address" className="form-label">Guardian Address</label>
              <textarea
                id="guardian.address"
                name="guardian.address"
                className="form-textarea"
                value={formData.guardian.address}
                onChange={handleChange}
                disabled={loading}
                rows="2"
              />
            </div>
          </div>

          <h2 className="form-title">Additional Information</h2>
          
          <div className="form-grid">
            <div className="form-group">
              <label htmlFor="emergency_contact" className="form-label">Emergency Contact *</label>
              <input
                type="tel"
                id="emergency_contact"
                name="emergency_contact"
                className="form-input"
                value={formData.emergency_contact}
                onChange={handleChange}
                required
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label htmlFor="blood_group" className="form-label">Blood Group</label>
              <input
                type="text"
                id="blood_group"
                name="blood_group"
                className="form-input"
                value={formData.blood_group}
                onChange={handleChange}
                disabled={loading}
                placeholder="e.g., A+, B-, O+"
              />
            </div>

            <div className="form-group form-group-full">
              <label htmlFor="medical_conditions" className="form-label">Medical Conditions</label>
              <textarea
                id="medical_conditions"
                name="medical_conditions"
                className="form-textarea"
                value={formData.medical_conditions}
                onChange={handleChange}
                disabled={loading}
                rows="3"
                placeholder="Any medical conditions or allergies..."
              />
            </div>
          </div>

          <div className="form-actions">
            <Link to="/students" className="btn-outline">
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
                  {isEditing ? 'Updating...' : 'Creating...'}
                </>
              ) : (
                isEditing ? 'Update Student' : 'Create Student'
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default StudentForm;