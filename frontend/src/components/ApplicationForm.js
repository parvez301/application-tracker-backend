import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useApplications } from '../context/ApplicationContext';
import { format } from 'date-fns';
import { 
  ArrowLeft, 
  Save, 
  Loader, 
  Building, 
  Briefcase, 
  FileText, 
  Calendar,
  AlertCircle,
  CheckCircle,
  Sparkles
} from 'lucide-react';
import LoadingSpinner from './LoadingSpinner';

const ApplicationForm = () => {
  const navigate = useNavigate();
  const { id } = useParams();
  const isEditing = Boolean(id);
  
  const {
    currentApplication,
    loading,
    fetchApplication,
    createApplication,
    updateApplication,
    clearCurrentApplication
  } = useApplications();

  const [formData, setFormData] = useState({
    company: '',
    role: '',
    job_description: '',
    resume_content: '',
    user_email: '',
    user_phone: '',
    deadline: '',
    user_timezone: Intl.DateTimeFormat().resolvedOptions().timeZone
  });
  
  const [submitting, setSubmitting] = useState(false);
  const [errors, setErrors] = useState({});
  const [touched, setTouched] = useState({});

  useEffect(() => {
    if (isEditing && id) {
      fetchApplication(id);
    } else {
      clearCurrentApplication();
      // Set default deadline to 4 weeks from now
      const defaultDeadline = new Date();
      defaultDeadline.setDate(defaultDeadline.getDate() + 28);
      setFormData(prev => ({
        ...prev,
        deadline: format(defaultDeadline, "yyyy-MM-dd'T'HH:mm")
      }));
    }
    
    return () => {
      clearCurrentApplication();
    };
  }, [id, isEditing, fetchApplication, clearCurrentApplication]);

  useEffect(() => {
    if (currentApplication && isEditing) {
      setFormData({
        company: currentApplication.company || '',
        role: currentApplication.role || '',
        job_description: currentApplication.job_description || '',
        resume_content: currentApplication.resume_content || '',
        user_email: currentApplication.user_email || '',
        user_phone: currentApplication.user_phone || '',
        user_timezone: currentApplication.user_timezone || Intl.DateTimeFormat().resolvedOptions().timeZone,
        deadline: currentApplication.deadline 
          ? format(new Date(currentApplication.deadline), "yyyy-MM-dd'T'HH:mm")
          : ''
      });
    }
  }, [currentApplication, isEditing]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    
    // Clear error when user starts typing (only if it exists)
    if (errors[name]) {
      setErrors(prev => {
        const newErrors = { ...prev };
        delete newErrors[name];
        return newErrors;
      });
    }
  };

  const handleBlur = (e) => {
    const { name } = e.target;
    setTouched(prev => ({
      ...prev,
      [name]: true
    }));
  };

  const validateForm = () => {
    const newErrors = {};
    
    if (!formData.company.trim()) {
      newErrors.company = 'Company name is required';
    }
    
    if (!formData.role.trim()) {
      newErrors.role = 'Job role is required';
    }
    
    if (!formData.job_description.trim()) {
      newErrors.job_description = 'Job description is required';
    } else if (formData.job_description.trim().length < 50) {
      newErrors.job_description = 'Job description should be at least 50 characters';
    }
    
    if (!formData.resume_content.trim()) {
      newErrors.resume_content = 'Resume content is required';
    } else if (formData.resume_content.trim().length < 100) {
      newErrors.resume_content = 'Resume content should be at least 100 characters';
    }
    
    if (!formData.user_email.trim()) {
      newErrors.user_email = 'Email address is required for reminders';
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.user_email)) {
      newErrors.user_email = 'Please enter a valid email address';
    }
    
    if (formData.deadline) {
      const deadline = new Date(formData.deadline);
      const now = new Date();
      if (deadline <= now) {
        newErrors.deadline = 'Deadline must be in the future';
      }
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Mark all fields as touched
    setTouched({
      company: true,
      role: true,
      job_description: true,
      resume_content: true,
      user_email: true,
      user_phone: true,
      user_timezone: true,
      deadline: true
    });
    
    if (!validateForm()) {
      return;
    }

    setSubmitting(true);
    
    try {
      const applicationData = {
        ...formData,
        deadline: formData.deadline ? new Date(formData.deadline).toISOString() : null
      };

      if (isEditing) {
        await updateApplication(id, applicationData);
      } else {
        await createApplication(applicationData);
      }
      
      navigate('/applications');
    } catch (error) {
      console.error('Error saving application:', error);
    } finally {
      setSubmitting(false);
    }
  };

  const FormField = ({ 
    label, 
    name, 
    type = 'text', 
    placeholder, 
    required = false, 
    textarea = false,
    rows = 4,
    helpText
  }) => {
    const hasError = touched[name] && errors[name];
    const fieldValue = formData[name] || '';
    
    return (
      <div className="mb-6">
        <label htmlFor={name} className="block text-sm font-medium text-gray-700 mb-2">
          {label}
          {required && <span className="text-red-500 ml-1">*</span>}
        </label>
        
        {textarea ? (
          <textarea
            id={name}
            name={name}
            value={fieldValue}
            onChange={handleChange}
            onBlur={handleBlur}
            placeholder={placeholder}
            rows={rows}
            className={`w-full px-3 py-2 border rounded-md shadow-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 ${
              hasError ? 'border-red-300' : 'border-gray-300'
            }`}
          />
        ) : (
          <input
            id={name}
            type={type}
            name={name}
            value={fieldValue}
            onChange={handleChange}
            onBlur={handleBlur}
            placeholder={placeholder}
            className={`w-full px-3 py-2 border rounded-md shadow-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 ${
              hasError ? 'border-red-300' : 'border-gray-300'
            }`}
          />
        )}
        
        {hasError && (
          <p className="mt-1 text-sm text-red-600 flex items-center gap-1">
            <AlertCircle className="h-4 w-4" />
            {errors[name]}
          </p>
        )}
        
        {helpText && !hasError && (
          <p className="mt-1 text-sm text-gray-500">
            {helpText}
          </p>
        )}
      </div>
    );
  };

  if (loading && isEditing) {
    return <LoadingSpinner />;
  }

  return (
    <div className="max-w-4xl mx-auto p-6">
      {/* Simple Header */}
      <div className="flex items-center gap-4 mb-8">
        <button
          onClick={() => navigate('/applications')}
          className="p-2 text-gray-600 hover:text-gray-900 rounded-md"
        >
          <ArrowLeft className="h-5 w-5" />
        </button>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            {isEditing ? 'Edit Application' : 'New Application'}
          </h1>
          <p className="text-gray-600">
            {isEditing ? 'Update your job application details' : 'Add a new job application to track'}
          </p>
        </div>
      </div>

      {/* Simple Form */}
      <div className="bg-white border border-gray-200 rounded-lg p-8">
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <FormField
              label="Company Name"
              name="company"
              placeholder="Enter company name..."
              required
              helpText="The name of the company you're applying to"
            />
            
            <FormField
              label="Job Role"
              name="role"
              placeholder="Enter job title..."
              required
              helpText="The position you're applying for"
            />
          </div>

          <FormField
            label="Job Description"
            name="job_description"
            placeholder="Paste the job description here..."
            required
            textarea
            rows={6}
            helpText="Include the full job description for AI-powered cover letter generation"
          />

          <FormField
            label="Your Resume Content"
            name="resume_content"
            placeholder="Paste your resume content here..."
            required
            textarea
            rows={8}
            helpText="Include your relevant experience, skills, and achievements"
          />

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <FormField
              label="Your Email Address"
              name="user_email"
              type="email"
              placeholder="Enter your email for reminders..."
              required
              helpText="We'll send you reminder emails about application deadlines"
            />
            
            <FormField
              label="Phone Number"
              name="user_phone"
              type="tel"
              placeholder="Enter your phone number..."
              helpText="Optional - for additional contact preferences"
            />
          </div>

          <div className="mb-6">
            <label htmlFor="deadline" className="block text-sm font-medium text-gray-700 mb-2">
              Application Deadline
            </label>
            <input
              id="deadline"
              type="datetime-local"
              name="deadline"
              value={formData.deadline}
              onChange={handleChange}
              onBlur={handleBlur}
              className={`w-full px-3 py-2 border rounded-md shadow-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 ${
                touched.deadline && errors.deadline ? 'border-red-300' : 'border-gray-300'
              }`}
            />
            {touched.deadline && errors.deadline && (
              <p className="mt-1 text-sm text-red-600 flex items-center gap-1">
                <AlertCircle className="h-4 w-4" />
                {errors.deadline}
              </p>
            )}
            <p className="mt-1 text-sm text-gray-500">
              When do you need to submit this application? (Your local time: {Intl.DateTimeFormat().resolvedOptions().timeZone})
            </p>
          </div>

          {/* Simple Submit Section */}
          <div className="flex items-center justify-end gap-4 pt-6 border-t border-gray-200">
            <button
              type="button"
              onClick={() => navigate('/applications')}
              className="px-4 py-2 text-gray-700 bg-gray-100 hover:bg-gray-200 rounded-md"
              disabled={submitting}
            >
              Cancel
            </button>
            
            <button
              type="submit"
              className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-md flex items-center gap-2 disabled:opacity-50"
              disabled={submitting}
            >
              {submitting ? (
                <>
                  <Loader className="h-4 w-4 animate-spin" />
                  <span>Saving...</span>
                </>
              ) : (
                <>
                  <Save className="h-4 w-4" />
                  <span>{isEditing ? 'Update Application' : 'Create Application'}</span>
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default ApplicationForm;