import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useApplications } from '../context/ApplicationContext';
import { 
  Search, 
  Filter, 
  Calendar, 
  Building,
  Eye,
  Edit,
  Trash2,
  Plus,
  ChevronLeft,
  ChevronRight,
  X,
  RefreshCw,
  SortAsc,
  SortDesc,
  MoreVertical
} from 'lucide-react';
import { format } from 'date-fns';
import LoadingSpinner from './LoadingSpinner';
import StatusBadge from './StatusBadge';
import StatusButtons from './StatusButtons';

const ApplicationList = () => {
  const {
    applications,
    loading,
    pagination,
    fetchApplications,
    deleteApplication
  } = useApplications();

  const [filters, setFilters] = useState({
    search: '',
    status: '',
    archived: false
  });
  
  const [currentPage, setCurrentPage] = useState(1);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(null);
  const [sortBy, setSortBy] = useState('created_at');
  const [sortOrder, setSortOrder] = useState('desc');

  useEffect(() => {
    loadApplications();
  }, [currentPage, filters, sortBy, sortOrder]);

  const loadApplications = () => {
    const params = {
      skip: (currentPage - 1) * 20,
      limit: 20,
      ...(filters.search && { company_search: filters.search }),
      ...(filters.status && { status_filter: filters.status }),
      ...(filters.archived !== null && { archived: filters.archived })
    };
    
    fetchApplications(params);
  };

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }));
    setCurrentPage(1); // Reset to first page when filtering
  };

  // Debounced search to prevent excessive API calls and cursor jumping
  const [searchValue, setSearchValue] = useState(filters.search);
  
  useEffect(() => {
    const delayedSearch = setTimeout(() => {
      if (searchValue !== filters.search) {
        handleFilterChange('search', searchValue);
      }
    }, 300);
    
    return () => clearTimeout(delayedSearch);
  }, [searchValue]);

  // Sync searchValue when filters.search changes from other sources
  useEffect(() => {
    setSearchValue(filters.search);
  }, [filters.search]);

  const handleDelete = async (id) => {
    try {
      await deleteApplication(id);
      setShowDeleteConfirm(null);
      // Reload current page
      loadApplications();
    } catch (error) {
      console.error('Error deleting application:', error);
    }
  };

  const handleSort = (field) => {
    if (sortBy === field) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(field);
      setSortOrder('desc');
    }
  };

  const clearFilters = () => {
    setFilters({ search: '', status: '', archived: false });
    setSearchValue('');
    setCurrentPage(1);
  };

  const totalPages = Math.ceil(pagination.total / pagination.perPage);

  if (loading && !applications?.length) {
    return <LoadingSpinner />;
  }

  const ApplicationCard = ({ application }) => (
    <div className="card card-interactive hover-lift animate-fadeIn mb-6">
      <div className="card-body">
        <div className="flex items-start justify-between">
          <div className="flex-1 min-w-0">
            <div className="flex items-start gap-4">
              <div className="p-3 bg-gradient-to-br from-blue-500 to-purple-600 rounded-xl flex-shrink-0">
                <Building className="h-6 w-6 text-white" />
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-start justify-between mb-3">
                  <div className="flex-1 min-w-0">
                    <h3 className="text-lg font-bold text-gray-900 truncate hover:text-blue-600 transition-colors">
                      {application.role}
                    </h3>
                    <p className="text-base text-gray-600 font-medium truncate">
                      {application.company}
                    </p>
                  </div>
                  <div className="flex items-center gap-2 ml-4">
                    <StatusBadge status={application.status} />
                    {application.archived && (
                      <span className="px-2 py-1 text-xs font-medium bg-gray-100 text-gray-600 rounded-full">
                        Archived
                      </span>
                    )}
                  </div>
                </div>
                
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-sm text-gray-500 mb-3">
                  <div className="flex items-center gap-2">
                    <Calendar className="h-4 w-4" />
                    <span>Applied: {format(new Date(application.created_at), 'MMM dd, yyyy')}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <Calendar className="h-4 w-4" />
                    <span>Deadline: {format(new Date(application.deadline), 'MMM dd, yyyy')}</span>
                  </div>
                </div>

                {application.job_description && (
                  <p className="text-sm text-gray-600 line-clamp-2">
                    {application.job_description.substring(0, 150)}...
                  </p>
                )}
              </div>
            </div>
          </div>
        </div>

        <div className="flex items-center justify-between mt-6 pt-4 border-t border-gray-100">
          <div className="flex items-center gap-2">
            <StatusButtons application={application} />
          </div>
          
          <div className="flex items-center gap-2">
            <Link
              to={`/applications/${application.id}`}
              className="p-2 text-gray-400 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-all duration-200 hover:scale-105"
              title="View Details"
            >
              <Eye className="h-4 w-4" />
            </Link>
            <Link
              to={`/applications/${application.id}/edit`}
              className="p-2 text-gray-400 hover:text-green-600 hover:bg-green-50 rounded-lg transition-all duration-200 hover:scale-105"
              title="Edit Application"
            >
              <Edit className="h-4 w-4" />
            </Link>
            <button
              onClick={() => setShowDeleteConfirm(application.id)}
              className="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-all duration-200 hover:scale-105"
              title="Delete Application"
            >
              <Trash2 className="h-4 w-4" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* Enhanced Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-6">
        <div className="space-y-3">
          <h1 className="text-4xl font-black text-gradient">Applications</h1>
          <p className="text-lg text-gray-600">
            Manage and track your job applications ({pagination.total} total)
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={loadApplications}
            className="p-2 text-gray-600 hover:text-gray-900 hover:bg-white/50 rounded-xl transition-all duration-200"
            title="Refresh"
          >
            <RefreshCw className="h-5 w-5" />
          </button>
          <Link
            to="/applications/new"
            className="btn btn-primary hover-glow flex items-center gap-2"
          >
            <Plus className="h-5 w-5" />
            <span>New Application</span>
          </Link>
        </div>
      </div>

      {/* Enhanced Filters */}
      <div className="card">
        <div className="card-body">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            {/* Search */}
            <div className="form-group">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                <input
                  type="text"
                  placeholder="Search companies or roles..."
                  value={searchValue}
                  onChange={(e) => setSearchValue(e.target.value)}
                  className="form-input pl-10"
                />
                {searchValue && (
                  <button
                    onClick={() => setSearchValue('')}
                    className="absolute right-3 top-1/2 transform -translate-y-1/2 p-1 text-gray-400 hover:text-gray-600"
                  >
                    <X className="h-4 w-4" />
                  </button>
                )}
              </div>
            </div>

            {/* Status Filter */}
            <div className="form-group">
              <select
                value={filters.status}
                onChange={(e) => handleFilterChange('status', e.target.value)}
                className="form-input"
              >
                <option value="">All Statuses</option>
                <option value="Applied">Applied</option>
                <option value="Interview">Interview</option>
                <option value="Offer">Offer</option>
                <option value="Rejected">Rejected</option>
                <option value="Withdrawn">Withdrawn</option>
              </select>
            </div>

            {/* Archived Filter */}
            <div className="form-group">
              <select
                value={filters.archived ? 'true' : 'false'}
                onChange={(e) => handleFilterChange('archived', e.target.value === 'true')}
                className="form-input"
              >
                <option value="false">Active</option>
                <option value="true">Archived</option>
                <option value="">All</option>
              </select>
            </div>

            {/* Sort */}
            <div className="form-group">
              <div className="flex gap-2">
                <select
                  value={sortBy}
                  onChange={(e) => setSortBy(e.target.value)}
                  className="form-input flex-1"
                >
                  <option value="created_at">Date Applied</option>
                  <option value="deadline">Deadline</option>
                  <option value="company">Company</option>
                  <option value="status">Status</option>
                </select>
                <button
                  onClick={() => setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')}
                  className="p-3 text-gray-600 hover:text-gray-900 hover:bg-white/50 rounded-lg transition-all duration-200"
                >
                  {sortOrder === 'asc' ? <SortAsc className="h-4 w-4" /> : <SortDesc className="h-4 w-4" />}
                </button>
              </div>
            </div>
          </div>

          {/* Active Filters */}
          {(filters.search || filters.status || filters.archived) && (
            <div className="flex items-center gap-2 mt-6 pt-4 border-t border-gray-100">
              <span className="text-sm font-medium text-gray-700">Active filters:</span>
              {filters.search && (
                <span className="inline-flex items-center gap-1 px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm">
                  Search: {filters.search}
                  <button
                    onClick={() => setSearchValue('')}
                    className="ml-1 hover:text-blue-600"
                  >
                    <X className="h-3 w-3" />
                  </button>
                </span>
              )}
              {filters.status && (
                <span className="inline-flex items-center gap-1 px-3 py-1 bg-green-100 text-green-800 rounded-full text-sm">
                  Status: {filters.status}
                  <button
                    onClick={() => handleFilterChange('status', '')}
                    className="ml-1 hover:text-green-600"
                  >
                    <X className="h-3 w-3" />
                  </button>
                </span>
              )}
              {filters.archived && (
                <span className="inline-flex items-center gap-1 px-3 py-1 bg-orange-100 text-orange-800 rounded-full text-sm">
                  Archived
                  <button
                    onClick={() => handleFilterChange('archived', false)}
                    className="ml-1 hover:text-orange-600"
                  >
                    <X className="h-3 w-3" />
                  </button>
                </span>
              )}
              <button
                onClick={clearFilters}
                className="text-sm text-gray-500 hover:text-gray-700 underline"
              >
                Clear all
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Applications Grid */}
      <div className="space-y-6">
        {applications?.length > 0 ? (
          applications.map((application, index) => (
            <ApplicationCard 
              key={application.id} 
              application={application}
            />
          ))
        ) : (
          <div className="card">
            <div className="card-body text-center py-16">
              <Building className="h-20 w-20 text-gray-300 mx-auto mb-6" />
              <h3 className="text-2xl font-bold text-gray-900 mb-3">No applications found</h3>
              <p className="text-gray-500 mb-8 text-lg">
                {filters.search || filters.status || filters.archived 
                  ? "Try adjusting your filters to see more results"
                  : "Start tracking your job applications to see them here"
                }
              </p>
              {!filters.search && !filters.status && !filters.archived && (
                <Link to="/applications/new" className="btn btn-primary btn-lg">
                  <Plus className="h-5 w-5" />
                  <span>Add First Application</span>
                </Link>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Enhanced Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-between mt-8">
          <div className="text-sm text-gray-600">
            Showing {((currentPage - 1) * pagination.perPage) + 1} to {Math.min(currentPage * pagination.perPage, pagination.total)} of {pagination.total} applications
          </div>
          
          <div className="flex items-center gap-2">
            <button
              onClick={() => setCurrentPage(currentPage - 1)}
              disabled={currentPage === 1}
              className="p-2 text-gray-600 hover:text-gray-900 hover:bg-white/50 rounded-lg transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <ChevronLeft className="h-5 w-5" />
            </button>
            
            <div className="flex items-center gap-1">
              {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                const page = i + 1;
                return (
                  <button
                    key={page}
                    onClick={() => setCurrentPage(page)}
                    className={`px-3 py-2 text-sm font-medium rounded-lg transition-all duration-200 ${
                      currentPage === page
                        ? 'bg-blue-500 text-white'
                        : 'text-gray-600 hover:text-gray-900 hover:bg-white/50'
                    }`}
                  >
                    {page}
                  </button>
                );
              })}
            </div>
            
            <button
              onClick={() => setCurrentPage(currentPage + 1)}
              disabled={currentPage === totalPages}
              className="p-2 text-gray-600 hover:text-gray-900 hover:bg-white/50 rounded-lg transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <ChevronRight className="h-5 w-5" />
            </button>
          </div>
        </div>
      )}

      {/* Delete Confirmation Modal */}
      {showDeleteConfirm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 animate-fadeIn">
          <div className="bg-white rounded-2xl p-6 max-w-md w-full mx-4 animate-scaleIn">
            <h3 className="text-lg font-bold text-gray-900 mb-3">Delete Application</h3>
            <p className="text-gray-600 mb-6">
              Are you sure you want to delete this application? This action cannot be undone.
            </p>
            <div className="flex items-center gap-3">
              <button
                onClick={() => setShowDeleteConfirm(null)}
                className="btn btn-secondary flex-1"
              >
                Cancel
              </button>
              <button
                onClick={() => handleDelete(showDeleteConfirm)}
                className="btn btn-danger flex-1"
              >
                Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ApplicationList;