import React, { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { useApplications } from '../context/ApplicationContext';
import { 
  ArrowLeft, 
  Building, 
  Calendar, 
  Clock,
  Edit,
  Trash2,
  FileText,
  RefreshCw,
  ExternalLink,
  Activity
} from 'lucide-react';
import { format, formatDistanceToNow } from 'date-fns';
import LoadingSpinner from './LoadingSpinner';
import StatusBadge from './StatusBadge';
import StatusButtons from './StatusButtons';
import { applicationService } from '../services/api';

const ApplicationDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const {
    currentApplication,
    loading,
    fetchApplication,
    deleteApplication,
    regenerateCoverLetter,
    clearCurrentApplication
  } = useApplications();

  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [showCoverLetter, setShowCoverLetter] = useState(false);
  const [coverLetterLoading, setCoverLetterLoading] = useState(false);
  const [workflowStatus, setWorkflowStatus] = useState(null);
  const [workflowLoading, setWorkflowLoading] = useState(false);

  useEffect(() => {
    if (id) {
      fetchApplication(id);
      fetchWorkflowStatus();
    }
    
    return () => {
      clearCurrentApplication();
    };
  }, [id, fetchApplication, clearCurrentApplication]);

  const fetchWorkflowStatus = async () => {
    try {
      setWorkflowLoading(true);
      const status = await applicationService.getWorkflowStatus(id);
      setWorkflowStatus(status);
    } catch (error) {
      console.error('Error fetching workflow status:', error);
    } finally {
      setWorkflowLoading(false);
    }
  };

  const handleDelete = async () => {
    try {
      await deleteApplication(id);
      navigate('/applications');
    } catch (error) {
      console.error('Error deleting application:', error);
    }
  };

  const handleRegenerateCoverLetter = async () => {
    try {
      setCoverLetterLoading(true);
      await regenerateCoverLetter(id);
    } catch (error) {
      console.error('Error regenerating cover letter:', error);
    } finally {
      setCoverLetterLoading(false);
    }
  };

  if (loading) {
    return <LoadingSpinner />;
  }

  if (!currentApplication) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500">Application not found</p>
        <Link to="/applications" className="btn btn-primary mt-4">
          Back to Applications
        </Link>
      </div>
    );
  }

  const app = currentApplication;

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <button
            onClick={() => navigate('/applications')}
            className="flex items-center text-gray-600 hover:text-gray-900"
          >
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back to Applications
          </button>
        </div>
        
        <div className="flex items-center space-x-3">
          <Link
            to={`/applications/${app.id}/edit`}
            className="btn btn-secondary flex items-center space-x-2"
          >
            <Edit className="h-4 w-4" />
            <span>Edit</span>
          </Link>
          <button
            onClick={() => setShowDeleteConfirm(true)}
            className="btn btn-danger flex items-center space-x-2"
          >
            <Trash2 className="h-4 w-4" />
            <span>Delete</span>
          </button>
        </div>
      </div>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Details */}
        <div className="lg:col-span-2 space-y-6">
          <div className="card">
            <div className="card-body">
              <div className="flex items-start justify-between mb-6">
                <div>
                  <h1 className="text-3xl font-bold text-gray-900 mb-2">
                    {app.role}
                  </h1>
                  <div className="flex items-center text-xl text-gray-600 mb-4">
                    <Building className="h-5 w-5 mr-2" />
                    {app.company}
                  </div>
                  <StatusBadge status={app.status} className="text-sm" />
                </div>
              </div>

              {/* Status Update Buttons */}
              {!app.archived && (
                <div className="mb-6">
                  <h3 className="text-sm font-medium text-gray-700 mb-3">
                    Update Status
                  </h3>
                  <StatusButtons 
                    applicationId={app.id} 
                    currentStatus={app.status}
                    size="md"
                  />
                </div>
              )}

              {/* Timeline */}
              <div className="border-t pt-6">
                <h3 className="text-lg font-medium text-gray-900 mb-4">
                  Timeline
                </h3>
                <div className="space-y-3">
                  <div className="flex items-center text-sm">
                    <div className="w-2 h-2 bg-blue-600 rounded-full mr-3"></div>
                    <span className="text-gray-600">
                      Applied {formatDistanceToNow(new Date(app.created_at), { addSuffix: true })}
                    </span>
                    <span className="text-gray-400 ml-2">
                      ({format(new Date(app.created_at), 'MMM dd, yyyy HH:mm')})
                    </span>
                  </div>
                  
                  {app.updated_at !== app.created_at && (
                    <div className="flex items-center text-sm">
                      <div className="w-2 h-2 bg-green-600 rounded-full mr-3"></div>
                      <span className="text-gray-600">
                        Last updated {formatDistanceToNow(new Date(app.updated_at), { addSuffix: true })}
                      </span>
                      <span className="text-gray-400 ml-2">
                        ({format(new Date(app.updated_at), 'MMM dd, yyyy HH:mm')})
                      </span>
                    </div>
                  )}
                  
                  <div className="flex items-center text-sm">
                    <div className={`w-2 h-2 rounded-full mr-3 ${
                      new Date(app.deadline) > new Date() ? 'bg-yellow-600' : 'bg-red-600'
                    }`}></div>
                    <span className="text-gray-600">
                      Deadline: {format(new Date(app.deadline), 'MMM dd, yyyy')}
                      {new Date(app.deadline) < new Date() && (
                        <span className="text-red-600 ml-2">(Overdue)</span>
                      )}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Job Description */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-lg font-medium text-gray-900">Job Description</h2>
            </div>
            <div className="card-body">
              <div className="whitespace-pre-wrap text-gray-700 text-sm leading-relaxed">
                {app.job_description}
              </div>
            </div>
          </div>

          {/* Cover Letter */}
          {app.cover_letter && (
            <div className="card">
              <div className="card-header flex items-center justify-between">
                <h2 className="text-lg font-medium text-gray-900 flex items-center">
                  <FileText className="h-5 w-5 mr-2" />
                  Cover Letter
                </h2>
                <div className="flex items-center space-x-2">
                  <button
                    onClick={handleRegenerateCoverLetter}
                    disabled={coverLetterLoading}
                    className="btn btn-secondary btn-sm flex items-center space-x-1"
                  >
                    <RefreshCw className={`h-4 w-4 ${coverLetterLoading ? 'animate-spin' : ''}`} />
                    <span>Regenerate</span>
                  </button>
                  <button
                    onClick={() => setShowCoverLetter(!showCoverLetter)}
                    className="btn btn-secondary btn-sm"
                  >
                    {showCoverLetter ? 'Hide' : 'Show'}
                  </button>
                </div>
              </div>
              {showCoverLetter && (
                <div className="card-body">
                  <div className="whitespace-pre-wrap text-gray-700 text-sm leading-relaxed">
                    {app.cover_letter}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Quick Info */}
          <div className="card">
            <div className="card-header">
              <h3 className="text-lg font-medium text-gray-900">Quick Info</h3>
            </div>
            <div className="card-body space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-500">Status</span>
                <StatusBadge status={app.status} />
              </div>
              
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-500">Applied</span>
                <span className="text-sm text-gray-900">
                  {format(new Date(app.created_at), 'MMM dd, yyyy')}
                </span>
              </div>
              
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-500">Deadline</span>
                <span className="text-sm text-gray-900">
                  {format(new Date(app.deadline), 'MMM dd, yyyy')}
                </span>
              </div>
              
              {app.archived && (
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-500">Archived</span>
                  <span className="text-sm text-yellow-600">Yes</span>
                </div>
              )}
            </div>
          </div>

          {/* Workflow Status */}
          <div className="card">
            <div className="card-header flex items-center justify-between">
              <h3 className="text-lg font-medium text-gray-900 flex items-center">
                <Activity className="h-5 w-5 mr-2" />
                Workflow Status
              </h3>
              <button
                onClick={fetchWorkflowStatus}
                disabled={workflowLoading}
                className="text-gray-400 hover:text-gray-600"
              >
                <RefreshCw className={`h-4 w-4 ${workflowLoading ? 'animate-spin' : ''}`} />
              </button>
            </div>
            <div className="card-body">
              {workflowLoading ? (
                <LoadingSpinner size="sm" />
              ) : workflowStatus ? (
                <div className="space-y-3 text-sm">
                  <div className="flex items-center justify-between">
                    <span className="text-gray-500">Workflow ID</span>
                    <code className="text-xs bg-gray-100 px-1 rounded">
                      {workflowStatus.workflow_id}
                    </code>
                  </div>
                  
                  <div className="flex items-center justify-between">
                    <span className="text-gray-500">DB Status</span>
                    <StatusBadge status={workflowStatus.database_status} />
                  </div>
                  
                  {workflowStatus.workflow_status && (
                    <div className="mt-3">
                      <span className="text-gray-500 block mb-2">Workflow Details</span>
                      <div className="bg-gray-50 p-2 rounded text-xs">
                        <pre className="whitespace-pre-wrap">
                          {JSON.stringify(workflowStatus.workflow_status, null, 2)}
                        </pre>
                      </div>
                    </div>
                  )}
                  
                  {workflowStatus.error && (
                    <div className="text-red-600 text-xs bg-red-50 p-2 rounded">
                      Error: {workflowStatus.error}
                    </div>
                  )}
                </div>
              ) : (
                <p className="text-sm text-gray-500">
                  Unable to fetch workflow status
                </p>
              )}
            </div>
          </div>

          {/* Actions */}
          <div className="card">
            <div className="card-header">
              <h3 className="text-lg font-medium text-gray-900">Actions</h3>
            </div>
            <div className="card-body space-y-3">
              <Link
                to={`/applications/${app.id}/edit`}
                className="w-full btn btn-secondary flex items-center justify-center space-x-2"
              >
                <Edit className="h-4 w-4" />
                <span>Edit Application</span>
              </Link>
              
              {app.cover_letter && (
                <button
                  onClick={handleRegenerateCoverLetter}
                  disabled={coverLetterLoading}
                  className="w-full btn btn-secondary flex items-center justify-center space-x-2"
                >
                  <RefreshCw className={`h-4 w-4 ${coverLetterLoading ? 'animate-spin' : ''}`} />
                  <span>Regenerate Cover Letter</span>
                </button>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Delete Confirmation Modal */}
      {showDeleteConfirm && (
        <div className="fixed inset-0 bg-gray-500 bg-opacity-75 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-sm w-full mx-4">
            <h3 className="text-lg font-medium text-gray-900 mb-4">
              Confirm Delete
            </h3>
            <p className="text-gray-500 mb-6">
              Are you sure you want to delete this application? This will also terminate
              the associated workflow. This action cannot be undone.
            </p>
            <div className="flex items-center justify-end space-x-3">
              <button
                onClick={() => setShowDeleteConfirm(false)}
                className="btn btn-secondary"
              >
                Cancel
              </button>
              <button
                onClick={handleDelete}
                className="btn btn-danger"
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

export default ApplicationDetail;