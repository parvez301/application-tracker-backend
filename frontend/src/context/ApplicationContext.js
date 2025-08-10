import React, { createContext, useContext, useReducer, useCallback } from 'react';
import { applicationService } from '../services/api';
import toast from 'react-hot-toast';

const ApplicationContext = createContext();

const initialState = {
  applications: [],
  loading: false,
  error: null,
  currentApplication: null,
  pagination: {
    total: 0,
    page: 1,
    perPage: 20
  }
};

const applicationReducer = (state, action) => {
  switch (action.type) {
    case 'SET_LOADING':
      return { ...state, loading: action.payload };
    
    case 'SET_ERROR':
      return { ...state, error: action.payload, loading: false };
    
    case 'SET_APPLICATIONS':
      return {
        ...state,
        applications: action.payload.applications,
        pagination: {
          total: action.payload.total,
          page: action.payload.page,
          perPage: action.payload.per_page
        },
        loading: false,
        error: null
      };
    
    case 'ADD_APPLICATION':
      return {
        ...state,
        applications: [action.payload, ...state.applications],
        loading: false
      };
    
    case 'UPDATE_APPLICATION':
      return {
        ...state,
        applications: state.applications.map(app =>
          app.id === action.payload.id ? action.payload : app
        ),
        currentApplication: state.currentApplication?.id === action.payload.id 
          ? action.payload 
          : state.currentApplication,
        loading: false
      };
    
    case 'DELETE_APPLICATION':
      return {
        ...state,
        applications: state.applications.filter(app => app.id !== action.payload),
        loading: false
      };
    
    case 'SET_CURRENT_APPLICATION':
      return { ...state, currentApplication: action.payload, loading: false };
    
    case 'CLEAR_CURRENT_APPLICATION':
      return { ...state, currentApplication: null };
    
    default:
      return state;
  }
};

export const ApplicationProvider = ({ children }) => {
  const [state, dispatch] = useReducer(applicationReducer, initialState);

  const setLoading = useCallback((loading) => {
    dispatch({ type: 'SET_LOADING', payload: loading });
  }, []);

  const setError = useCallback((error) => {
    dispatch({ type: 'SET_ERROR', payload: error });
    if (error) {
      toast.error(error);
    }
  }, []);

  const fetchApplications = useCallback(async (params = {}) => {
    try {
      setLoading(true);
      const response = await applicationService.getApplications(params);
      dispatch({ type: 'SET_APPLICATIONS', payload: response });
    } catch (error) {
      setError(error.message || 'Failed to fetch applications');
    }
  }, [setLoading, setError]);

  const fetchApplication = useCallback(async (id) => {
    try {
      setLoading(true);
      const application = await applicationService.getApplication(id);
      dispatch({ type: 'SET_CURRENT_APPLICATION', payload: application });
      return application;
    } catch (error) {
      setError(error.message || 'Failed to fetch application');
      throw error;
    }
  }, [setLoading, setError]);

  const createApplication = useCallback(async (applicationData) => {
    try {
      setLoading(true);
      const newApplication = await applicationService.createApplication(applicationData);
      dispatch({ type: 'ADD_APPLICATION', payload: newApplication });
      toast.success('Application created successfully!');
      return newApplication;
    } catch (error) {
      setError(error.message || 'Failed to create application');
      throw error;
    }
  }, [setLoading, setError]);

  const updateApplication = useCallback(async (id, applicationData) => {
    try {
      setLoading(true);
      const updatedApplication = await applicationService.updateApplication(id, applicationData);
      dispatch({ type: 'UPDATE_APPLICATION', payload: updatedApplication });
      toast.success('Application updated successfully!');
      return updatedApplication;
    } catch (error) {
      setError(error.message || 'Failed to update application');
      throw error;
    }
  }, [setLoading, setError]);

  const updateApplicationStatus = useCallback(async (id, status) => {
    try {
      setLoading(true);
      const updatedApplication = await applicationService.updateApplicationStatus(id, status);
      dispatch({ type: 'UPDATE_APPLICATION', payload: updatedApplication });
      toast.success(`Status updated to ${status}!`);
      return updatedApplication;
    } catch (error) {
      setError(error.message || 'Failed to update status');
      throw error;
    }
  }, [setLoading, setError]);

  const deleteApplication = useCallback(async (id) => {
    try {
      setLoading(true);
      await applicationService.deleteApplication(id);
      dispatch({ type: 'DELETE_APPLICATION', payload: id });
      toast.success('Application deleted successfully!');
    } catch (error) {
      setError(error.message || 'Failed to delete application');
      throw error;
    }
  }, [setLoading, setError]);

  const regenerateCoverLetter = useCallback(async (id) => {
    try {
      setLoading(true);
      const response = await applicationService.regenerateCoverLetter(id);
      // Fetch updated application to get new cover letter
      const updatedApplication = await applicationService.getApplication(id);
      dispatch({ type: 'UPDATE_APPLICATION', payload: updatedApplication });
      toast.success('Cover letter regenerated successfully!');
      return response;
    } catch (error) {
      setError(error.message || 'Failed to regenerate cover letter');
      throw error;
    }
  }, [setLoading, setError]);

  const clearCurrentApplication = useCallback(() => {
    dispatch({ type: 'CLEAR_CURRENT_APPLICATION' });
  }, []);

  const value = {
    ...state,
    fetchApplications,
    fetchApplication,
    createApplication,
    updateApplication,
    updateApplicationStatus,
    deleteApplication,
    regenerateCoverLetter,
    clearCurrentApplication,
    setError
  };

  return (
    <ApplicationContext.Provider value={value}>
      {children}
    </ApplicationContext.Provider>
  );
};

export const useApplications = () => {
  const context = useContext(ApplicationContext);
  if (context === undefined) {
    throw new Error('useApplications must be used within an ApplicationProvider');
  }
  return context;
};