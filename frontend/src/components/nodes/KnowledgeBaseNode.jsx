import React from 'react';
import { Handle, Position } from '@xyflow/react';
import { BookOpen } from 'lucide-react';

const KnowledgeBaseNode = ({ data, selected }) => {
  return (
    <div className={`bg-white rounded-lg border-2 transition-all duration-200 min-w-[220px] ${
      selected ? 'border-green-500 shadow-lg' : 'border-gray-200 shadow-sm'
    }`}>
      <Handle type="target" position={Position.Left} className="w-3 h-3 bg-green-500" />

      <div className="p-4">
        <div className="flex items-center space-x-3 mb-3">
          <div className="w-8 h-8 bg-green-500 rounded-lg flex items-center justify-center">
            <BookOpen className="w-4 h-4 text-white" />
          </div>
          <div>
            <h3 className="font-medium text-gray-900 text-sm">Knowledge Base</h3>
            <p className="text-xs text-gray-600">Document processing</p>
          </div>
        </div>
      </div>

      <Handle type="source" position={Position.Right} className="w-3 h-3 bg-green-500" />
    </div>
  );
};

export default KnowledgeBaseNode;