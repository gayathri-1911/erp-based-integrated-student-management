import React from 'react';
import { useAuth } from '../App';
import { useLocation } from 'react-router-dom';

const Header = () => {
  const { user, logout } = useAuth();
  const location = useLocation();

  const getPageTitle = () => {
    const path = location.pathname;
    if (path === '/dashboard' || path === '/') return 'Dashboard';
    if (path.startsWith('/students')) return 'Students';
    if (path.startsWith('/programs')) return 'Programs';
    if (path.startsWith('/courses')) return 'Courses';
    if (path.startsWith('/reports')) return 'Reports';
    return 'Admin Panel';
  };

  const getInitials = (name) => {
    return name
      .split(' ')
      .map(word => word[0])
      .join('')
      .toUpperCase()
      .slice(0, 2);
  };

  return (
    <header className="header">
      <div>
        <h1 className="header-title">{getPageTitle()}</h1>
      </div>
      
      <div className="header-actions">
        <div className="user-info">
          <div className="user-avatar">
            {user?.full_name ? getInitials(user.full_name) : 'AD'}
          </div>
          <div>
            <div className="user-name">{user?.full_name || 'Admin'}</div>
            <div className="text-sm text-gray-500">{user?.email}</div>
          </div>
        </div>
        
        <button
          onClick={logout}
          className="btn-ghost"
          title="Logout"
        >
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
          </svg>
        </button>
      </div>
    </header>
  );
};

export default Header;