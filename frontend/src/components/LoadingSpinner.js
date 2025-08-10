import React from 'react';
import { Loader, Sparkles } from 'lucide-react';

const LoadingSpinner = ({ 
  size = 'default', 
  text = 'Loading...', 
  variant = 'spinner',
  fullScreen = false 
}) => {
  const sizeClasses = {
    sm: 'w-6 h-6',
    default: 'w-8 h-8',
    lg: 'w-12 h-12',
    xl: 'w-16 h-16'
  };

  const textSizes = {
    sm: 'text-sm',
    default: 'text-base',
    lg: 'text-lg',
    xl: 'text-xl'
  };

  const containerClasses = fullScreen 
    ? 'fixed inset-0 bg-black bg-opacity-50 backdrop-blur-sm flex items-center justify-center z-50'
    : 'flex items-center justify-center py-12';

  const SpinnerVariant = () => {
    switch (variant) {
      case 'dots':
        return (
          <div className="flex space-x-1">
            <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
            <div className="w-2 h-2 bg-purple-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
            <div className="w-2 h-2 bg-pink-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
          </div>
        );
      
      case 'pulse':
        return (
          <div className="relative">
            <div className={`${sizeClasses[size] || sizeClasses.default} bg-gradient-to-r from-blue-500 to-purple-600 rounded-full animate-pulse`}></div>
            <div className="absolute inset-0 bg-gradient-to-r from-purple-500 to-pink-600 rounded-full animate-ping opacity-75"></div>
          </div>
        );
      
      case 'ripple':
        return (
          <div className="relative">
            <div className={`${sizeClasses[size] || sizeClasses.default} border-4 border-blue-200 rounded-full`}></div>
            <div className={`absolute inset-0 ${sizeClasses[size] || sizeClasses.default} border-4 border-blue-500 rounded-full animate-ping`}></div>
            <div className={`absolute inset-2 ${sizeClasses[size] || sizeClasses.default} border-4 border-purple-500 rounded-full animate-ping`} style={{ animationDelay: '0.5s' }}></div>
          </div>
        );
      
      case 'gradient':
        return (
          <div className="relative">
            <div className={`${sizeClasses[size] || sizeClasses.default} bg-gradient-to-r from-blue-500 via-purple-500 to-pink-500 rounded-full animate-spin`}></div>
            <div className="absolute inset-1 bg-white rounded-full"></div>
            <div className="absolute inset-0 bg-gradient-to-r from-blue-500 via-purple-500 to-pink-500 rounded-full animate-spin opacity-20"></div>
          </div>
        );
      
      default:
        return (
          <div className="relative">
            <Loader className={`${sizeClasses[size] || sizeClasses.default} text-blue-500 animate-spin`} />
            <div className="absolute inset-0 bg-gradient-to-r from-blue-500 to-purple-600 rounded-full animate-ping opacity-20"></div>
          </div>
        );
    }
  };

  return (
    <div className={containerClasses}>
      <div className="text-center space-y-4">
        <div className="relative">
          <SpinnerVariant />
          
          {/* Enhanced sparkle effects */}
          <div className="absolute -top-2 -right-2">
            <Sparkles className="w-4 h-4 text-purple-500 animate-pulse" />
          </div>
          <div className="absolute -bottom-2 -left-2">
            <Sparkles className="w-3 h-3 text-pink-500 animate-pulse" style={{ animationDelay: '0.5s' }} />
          </div>
        </div>
        
        {text && (
          <div className="space-y-2">
            <p className={`${textSizes[size] || textSizes.default} font-medium text-gray-700`}>
              {text}
            </p>
            <div className="flex items-center justify-center space-x-1">
              <div className="w-1 h-1 bg-blue-500 rounded-full animate-pulse"></div>
              <div className="w-1 h-1 bg-purple-500 rounded-full animate-pulse" style={{ animationDelay: '0.2s' }}></div>
              <div className="w-1 h-1 bg-pink-500 rounded-full animate-pulse" style={{ animationDelay: '0.4s' }}></div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default LoadingSpinner;