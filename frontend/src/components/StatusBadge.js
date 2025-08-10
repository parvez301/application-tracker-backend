import React from 'react';
import { 
  CheckCircle, 
  Clock, 
  XCircle, 
  Archive, 
  UserCheck,
  AlertCircle
} from 'lucide-react';

const StatusBadge = ({ status, size = 'default', pulse = false }) => {
  const getStatusConfig = (status) => {
    switch (status) {
      case 'Applied':
        return {
          icon: Clock,
          className: 'status-applied',
          label: 'Applied',
          color: 'text-blue-600',
          bgColor: 'bg-blue-50',
          borderColor: 'border-blue-200'
        };
      case 'Interview':
        return {
          icon: UserCheck,
          className: 'status-interview',
          label: 'Interview',
          color: 'text-orange-600',
          bgColor: 'bg-orange-50',
          borderColor: 'border-orange-200'
        };
      case 'Offer':
        return {
          icon: CheckCircle,
          className: 'status-offer',
          label: 'Offer',
          color: 'text-green-600',
          bgColor: 'bg-green-50',
          borderColor: 'border-green-200'
        };
      case 'Rejected':
        return {
          icon: XCircle,
          className: 'status-rejected',
          label: 'Rejected',
          color: 'text-red-600',
          bgColor: 'bg-red-50',
          borderColor: 'border-red-200'
        };
      case 'Withdrawn':
        return {
          icon: AlertCircle,
          className: 'status-withdrawn',
          label: 'Withdrawn',
          color: 'text-gray-600',
          bgColor: 'bg-gray-50',
          borderColor: 'border-gray-200'
        };
      case 'Archived':
        return {
          icon: Archive,
          className: 'status-archived',
          label: 'Archived',
          color: 'text-gray-500',
          bgColor: 'bg-gray-100',
          borderColor: 'border-gray-300'
        };
      default:
        return {
          icon: Clock,
          className: 'status-applied',
          label: status || 'Applied',
          color: 'text-blue-600',
          bgColor: 'bg-blue-50',
          borderColor: 'border-blue-200'
        };
    }
  };

  const config = getStatusConfig(status);
  const Icon = config.icon;

  const sizeClasses = {
    sm: 'px-2 py-1 text-xs',
    default: 'px-3 py-1.5 text-sm',
    lg: 'px-4 py-2 text-base',
    xl: 'px-5 py-2.5 text-lg'
  };

  const iconSizes = {
    sm: 'h-3 w-3',
    default: 'h-4 w-4',
    lg: 'h-5 w-5',
    xl: 'h-6 w-6'
  };

  return (
    <div 
      className={`
        inline-flex items-center gap-2 px-3 py-1.5 rounded-full font-semibold
        border transition-all duration-200 relative overflow-hidden
        ${config.bgColor} ${config.borderColor} ${config.color}
        ${sizeClasses[size] || sizeClasses.default}
        ${pulse ? 'status-badge-pulse' : ''}
        hover:scale-105 hover:shadow-md
      `}
    >
      <Icon className={`${iconSizes[size] || iconSizes.default} flex-shrink-0`} />
      <span className="font-medium">{config.label}</span>
      
      {/* Enhanced shimmer effect */}
      <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/20 to-transparent transform -skew-x-12 -translate-x-full group-hover:translate-x-full transition-transform duration-1000"></div>
    </div>
  );
};

export default StatusBadge;