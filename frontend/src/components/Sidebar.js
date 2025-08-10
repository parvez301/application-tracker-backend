import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { 
  Home, 
  Briefcase, 
  Plus, 
  ChevronLeft,
  ChevronRight,
  Search,
  Bell,
  User,
  Settings,
  BarChart3,
  Calendar,
  Archive,
  HelpCircle,
  Sparkles
} from 'lucide-react';

const Sidebar = ({ collapsed, setCollapsed }) => {
  const location = useLocation();
  const [searchFocus, setSearchFocus] = useState(false);
  
  const isActive = (path) => {
    if (path === '/') {
      return location.pathname === path;
    }
    return location.pathname.startsWith(path);
  };

  const mainNavItems = [
    { path: '/', label: 'Dashboard', icon: Home },
    { path: '/applications', label: 'Applications', icon: Briefcase },
    { path: '/analytics', label: 'Analytics', icon: BarChart3, soon: true },
    { path: '/calendar', label: 'Calendar', icon: Calendar, soon: true },
  ];

  const bottomNavItems = [
    { path: '/archive', label: 'Archive', icon: Archive, soon: true },
    { path: '/help', label: 'Help', icon: HelpCircle, soon: true },
    { path: '/settings', label: 'Settings', icon: Settings, soon: true },
  ];

  return (
    <div className={`fixed left-0 top-0 h-full bg-white border-r border-gray-200 transition-all duration-300 z-40 ${collapsed ? 'w-20' : 'w-72'} shadow-sm`}>
      {/* Header */}
      <div className="p-6 border-b border-gray-200/50">
        <div className="flex items-center justify-between">
          {!collapsed && (
            <div className="flex items-center space-x-3">
              <div className="relative">
                <div className="p-2.5 bg-gradient-to-br from-blue-500 via-purple-500 to-pink-500 rounded-xl shadow-lg">
                  <Briefcase className="h-6 w-6 text-white" />
                </div>
                <div className="absolute -top-1 -right-1 w-3 h-3 bg-gradient-to-br from-yellow-400 to-orange-500 rounded-full animate-pulse"></div>
              </div>
              <div className="flex flex-col">
                <span className="text-xl font-black text-gradient leading-tight">Job Tracker</span>
                <div className="flex items-center space-x-2">
                  <span className="text-xs text-gray-500 font-medium">Pro</span>
                  <Sparkles className="h-3 w-3 text-purple-500 animate-pulse" />
                </div>
              </div>
            </div>
          )}
          
          <button
            onClick={() => setCollapsed(!collapsed)}
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors ml-auto"
          >
            {collapsed ? (
              <ChevronRight className="h-5 w-5 text-gray-600" />
            ) : (
              <ChevronLeft className="h-5 w-5 text-gray-600" />
            )}
          </button>
        </div>
        
        {/* Search */}
        {!collapsed && (
          <div className="mt-4">
            <div className={`relative transition-all duration-200 ${searchFocus ? 'transform scale-105' : ''}`}>
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
              <input
                type="text"
                placeholder="Search applications..."
                className="w-full pl-10 pr-4 py-2.5 bg-gray-50/80 border border-gray-200/50 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500/50 transition-all"
                onFocus={() => setSearchFocus(true)}
                onBlur={() => setSearchFocus(false)}
              />
            </div>
          </div>
        )}
      </div>

      {/* Navigation */}
      <div className="flex-1 p-4">
        <nav className="space-y-2">
          {mainNavItems.map((item) => {
            const Icon = item.icon;
            const active = isActive(item.path);
            
            return (
              <Link
                key={item.path}
                to={item.soon ? '#' : item.path}
                className={`group flex items-center p-3 rounded-xl transition-all duration-200 relative overflow-hidden ${
                  active
                    ? 'bg-gradient-to-r from-blue-500 to-purple-600 text-white shadow-lg'
                    : item.soon
                    ? 'text-gray-400 hover:text-gray-500 hover:bg-gray-50 cursor-not-allowed'
                    : 'text-gray-700 hover:text-gray-900 hover:bg-white/80 hover:shadow-md hover:scale-105'
                }`}
              >
                <div className="relative flex-shrink-0">
                  <Icon className={`h-5 w-5 transition-transform group-hover:scale-110 ${collapsed ? 'mx-auto' : ''}`} />
                  {active && (
                    <div className="absolute -top-1 -right-1 w-2 h-2 bg-yellow-400 rounded-full animate-pulse"></div>
                  )}
                </div>
                
                {!collapsed && (
                  <div className="ml-4 flex-1 flex items-center justify-between">
                    <span className="font-semibold text-sm">{item.label}</span>
                    {item.soon && (
                      <span className="text-xs bg-gray-200 text-gray-600 px-2 py-1 rounded-full">
                        Soon
                      </span>
                    )}
                  </div>
                )}
                
                {/* Active indicator shimmer */}
                {active && (
                  <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/20 to-transparent transform -skew-x-12 -translate-x-full group-hover:translate-x-full transition-transform duration-1000"></div>
                )}
              </Link>
            );
          })}
        </nav>
        
        {/* Quick Actions */}
        <div className="mt-8">
          {!collapsed && (
            <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3 px-3">
              Quick Actions
            </p>
          )}
          
          <Link
            to="/applications/new"
            className="group flex items-center p-3 rounded-xl bg-gradient-to-r from-green-500 to-emerald-600 text-white shadow-lg hover:shadow-xl hover:scale-105 transition-all duration-200 relative overflow-hidden"
          >
            <div className="relative flex-shrink-0">
              <Plus className={`h-5 w-5 ${collapsed ? 'mx-auto' : ''}`} />
              <div className="absolute -top-1 -right-1 w-2 h-2 bg-yellow-400 rounded-full animate-ping"></div>
            </div>
            {!collapsed && (
              <span className="ml-4 font-semibold text-sm">New Application</span>
            )}
            
            {/* Shimmer effect */}
            <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/20 to-transparent transform -skew-x-12 -translate-x-full group-hover:translate-x-full transition-transform duration-1000"></div>
          </Link>
        </div>
      </div>

      {/* Bottom Navigation */}
      <div className="border-t border-gray-200/50 p-4">
        <nav className="space-y-2">
          {bottomNavItems.map((item) => {
            const Icon = item.icon;
            
            return (
              <Link
                key={item.path}
                to={item.soon ? '#' : item.path}
                className={`group flex items-center p-2.5 rounded-lg transition-all duration-200 ${
                  item.soon
                    ? 'text-gray-400 hover:text-gray-500 hover:bg-gray-50 cursor-not-allowed'
                    : 'text-gray-600 hover:text-gray-900 hover:bg-white/80'
                }`}
              >
                <Icon className={`h-4 w-4 ${collapsed ? 'mx-auto' : ''}`} />
                {!collapsed && (
                  <div className="ml-3 flex-1 flex items-center justify-between">
                    <span className="text-sm font-medium">{item.label}</span>
                    {item.soon && (
                      <span className="text-xs bg-gray-200 text-gray-600 px-1.5 py-0.5 rounded">
                        Soon
                      </span>
                    )}
                  </div>
                )}
              </Link>
            );
          })}
        </nav>
        
        {/* User Profile */}
        <div className="mt-4 pt-4 border-t border-gray-200/50">
          <div className="flex items-center space-x-3 p-2.5 rounded-lg hover:bg-gray-50 transition-colors cursor-pointer group">
            <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center">
              <User className="h-4 w-4 text-white" />
            </div>
            {!collapsed && (
              <div className="flex-1">
                <p className="text-sm font-semibold text-gray-900">Welcome</p>
                <p className="text-xs text-gray-500">Manage your profile</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Sidebar;