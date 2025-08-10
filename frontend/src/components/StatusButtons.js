import React, { useState } from 'react';
import { useApplications } from '../context/ApplicationContext';
import { 
  CheckCircle, 
  Clock, 
  XCircle, 
  Archive, 
  UserCheck,
  AlertCircle,
  ChevronDown,
  Loader
} from 'lucide-react';
import toast from 'react-hot-toast';

const StatusButtons = ({ application, size = 'default' }) => {
  const { updateApplicationStatus } = useApplications();
  const [updating, setUpdating] = useState(false);
  const [showDropdown, setShowDropdown] = useState(false);

  const statusOptions = [
    { value: 'Applied', label: 'Applied', icon: Clock, color: 'text-blue-600', bgColor: 'bg-blue-50', borderColor: 'border-blue-200' },
    { value: 'Interview', label: 'Interview', icon: UserCheck, color: 'text-orange-600', bgColor: 'bg-orange-50', borderColor: 'border-orange-200' },
    { value: 'Offer', label: 'Offer', icon: CheckCircle, color: 'text-green-600', bgColor: 'bg-green-50', borderColor: 'border-green-200' },
    { value: 'Rejected', label: 'Rejected', icon: XCircle, color: 'text-red-600', bgColor: 'bg-red-50', borderColor: 'border-red-200' },
    { value: 'Withdrawn', label: 'Withdrawn', icon: AlertCircle, color: 'text-gray-600', bgColor: 'bg-gray-50', borderColor: 'border-gray-200' },
  ];

  const currentStatus = statusOptions.find(option => option.value === application.status) || statusOptions[0];

  const handleStatusUpdate = async (newStatus) => {
    if (newStatus === application.status) {
      setShowDropdown(false);
      return;
    }

    setUpdating(true);
    setShowDropdown(false);

    try {
      await updateApplicationStatus(application.id, newStatus);
      toast.success(`Status updated to ${newStatus}`);
    } catch (error) {
      console.error('Error updating status:', error);
      toast.error('Failed to update status');
    } finally {
      setUpdating(false);
    }
  };

  const sizeClasses = {
    sm: 'px-2 py-1 text-xs',
    default: 'px-3 py-1.5 text-sm',
    lg: 'px-4 py-2 text-base'
  };

  const iconSizes = {
    sm: 'h-3 w-3',
    default: 'h-4 w-4',
    lg: 'h-5 w-5'
  };

  if (updating) {
    return (
      <div className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-full font-semibold border transition-all duration-200 ${currentStatus.bgColor} ${currentStatus.borderColor} ${currentStatus.color} ${sizeClasses[size] || sizeClasses.default}`}>
        <Loader className={`${iconSizes[size] || iconSizes.default} animate-spin`} />
        <span className="font-medium">Updating...</span>
      </div>
    );
  }

  return (
    <div className="relative">
      {/* Current Status Display */}
      <button
        onClick={() => setShowDropdown(!showDropdown)}
        className={`
          inline-flex items-center gap-2 px-3 py-1.5 rounded-full font-semibold
          border transition-all duration-200 relative overflow-hidden
          ${currentStatus.bgColor} ${currentStatus.borderColor} ${currentStatus.color}
          ${sizeClasses[size] || sizeClasses.default}
          hover:scale-105 hover:shadow-md cursor-pointer
        `}
      >
        <currentStatus.icon className={`${iconSizes[size] || iconSizes.default} flex-shrink-0`} />
        <span className="font-medium">{currentStatus.label}</span>
        <ChevronDown className={`${iconSizes[size] || iconSizes.default} transition-transform duration-200 ${showDropdown ? 'rotate-180' : ''}`} />
        
        {/* Enhanced shimmer effect */}
        <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/20 to-transparent transform -skew-x-12 -translate-x-full group-hover:translate-x-full transition-transform duration-1000"></div>
      </button>

      {/* Dropdown Menu */}
      {showDropdown && (
        <div className="absolute top-full left-0 mt-2 w-48 bg-white rounded-xl shadow-2xl border border-gray-200 z-50 animate-scaleIn">
          <div className="py-2">
            {statusOptions.map((option) => {
              const Icon = option.icon;
              const isActive = option.value === application.status;
              
              return (
                <button
                  key={option.value}
                  onClick={() => handleStatusUpdate(option.value)}
                  className={`
                    w-full flex items-center gap-3 px-4 py-3 text-left transition-all duration-200
                    ${isActive 
                      ? `${option.bgColor} ${option.color} font-semibold` 
                      : 'text-gray-700 hover:bg-gray-50'
                    }
                    first:rounded-t-xl last:rounded-b-xl
                  `}
                >
                  <Icon className={`${iconSizes[size] || iconSizes.default} flex-shrink-0`} />
                  <span className="font-medium">{option.label}</span>
                  {isActive && (
                    <div className="ml-auto">
                      <div className="w-2 h-2 bg-current rounded-full"></div>
                    </div>
                  )}
                </button>
              );
            })}
          </div>
        </div>
      )}

      {/* Backdrop to close dropdown */}
      {showDropdown && (
        <div 
          className="fixed inset-0 z-40" 
          onClick={() => setShowDropdown(false)}
        />
      )}
    </div>
  );
};

export default StatusButtons;