import React, { useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useApplications } from '../context/ApplicationContext';
import { Plus, Briefcase } from 'lucide-react';

const Dashboard = () => {
  const {
    applications,
    loading,
    fetchApplications
  } = useApplications();

  useEffect(() => {
    fetchApplications();
  }, [fetchApplications]);

  const totalApplications = applications.length;
  const recentApplications = applications.slice(0, 5);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-8">
        <div className="text-gray-600">Loading...</div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Dashboard</h1>
        <p className="text-gray-600">Track your job applications</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white p-6 rounded-lg border">
          <div className="flex items-center">
            <Briefcase className="h-8 w-8 text-blue-600" />
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Applications</p>
              <p className="text-2xl font-bold text-gray-900">{totalApplications}</p>
            </div>
          </div>
        </div>
        
        <div className="bg-white p-6 rounded-lg border">
          <div className="ml-4">
            <p className="text-sm font-medium text-gray-600">Status</p>
            <p className="text-lg text-gray-900">Active Tracking</p>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg border">
          <Link
            to="/applications/new"
            className="flex items-center justify-center w-full h-full text-blue-600 hover:text-blue-700"
          >
            <Plus className="h-6 w-6 mr-2" />
            Add New Application
          </Link>
        </div>
      </div>

      {recentApplications.length > 0 && (
        <div className="bg-white rounded-lg border">
          <div className="px-6 py-4 border-b">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-medium text-gray-900">Recent Applications</h2>
              <Link
                to="/applications"
                className="text-sm text-blue-600 hover:text-blue-700"
              >
                View All
              </Link>
            </div>
          </div>
          <div className="divide-y divide-gray-200">
            {recentApplications.map((app) => (
              <div key={app._id} className="px-6 py-4 hover:bg-gray-50">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-gray-900">{app.company}</p>
                    <p className="text-sm text-gray-600">{app.role}</p>
                  </div>
                  <span className="inline-flex px-2 py-1 text-xs font-semibold rounded-full bg-green-100 text-green-800">
                    {app.status || 'Applied'}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {totalApplications === 0 && (
        <div className="text-center py-12 bg-white rounded-lg border">
          <Briefcase className="mx-auto h-12 w-12 text-gray-400 mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">No applications yet</h3>
          <p className="text-gray-600 mb-6">Start tracking your job applications</p>
          <Link
            to="/applications/new"
            className="inline-flex items-center gap-2 px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-md"
          >
            <Plus className="h-4 w-4" />
            Add Your First Application
          </Link>
        </div>
      )}
    </div>
  );
};

export default Dashboard;