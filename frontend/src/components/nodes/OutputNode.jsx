import React from 'react';
import { Handle, Position } from '@xyflow/react';
import { FileText } from 'lucide-react';

const OutputNode = ({ data, selected }) => {
  return (
    <div className={`bg-white rounded-lg border-2 transition-all duration-200 min-w-[200px] ${
      selected ? 'border-red-500 shadow-lg' : 'border-gray-200 shadow-sm'
    }`}>
      <Handle type="target" position={Position.Left} className="w-3 h-3 bg-red-500" />

      <div className="p-4">
        <div className="flex items-center space-x-3 mb-3">
          <div className="w-8 h-8 bg-red-500 rounded-lg flex items-center justify-center">
            <FileText className="w-4 h-4 text-white" />
          </div>
          <div>
            <h3 className="font-medium text-gray-900 text-sm">Output</h3>
            <p className="text-xs text-gray-600">Final result</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default OutputNode;