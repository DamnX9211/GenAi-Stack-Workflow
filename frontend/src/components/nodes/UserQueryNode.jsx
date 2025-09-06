import React from 'react';
import { Handle, Position } from '@xyflow/react';
import { MessageSquare } from 'lucide-react';

const UserQueryNode = ({ data, selected }) => {
  return (
    <div className={`bg-white rounded-lg border-2 transition-all duration-200 min-w-[200px] ${
      selected ? 'border-blue-500 shadow-lg' : 'border-gray-200 shadow-sm'
    }`}>
      <div className="p-4">
        <div className="flex items-center space-x-3 mb-3">
          <div className="w-8 h-8 bg-blue-500 rounded-lg flex items-center justify-center">
            <MessageSquare className="w-4 h-4 text-white" />
          </div>
          <div>
            <h3 className="font-medium text-gray-900 text-sm">User Query</h3>
            <p className="text-xs text-gray-600">Entry point for queries</p>
          </div>
        </div>
      </div>

      <Handle type="source" position={Position.Right} className="w-3 h-3 bg-blue-500" />
    </div>
  );
};

export default UserQueryNode;