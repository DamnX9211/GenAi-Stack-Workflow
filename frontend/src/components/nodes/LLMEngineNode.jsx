import React from 'react';
import { Handle, Position } from '@xyflow/react';
import { Brain } from 'lucide-react';

const LLMEngineNode = ({ data, selected }) => {
  return (
    <div className={`bg-white rounded-lg border-2 transition-all duration-200 min-w-[240px] ${
      selected ? 'border-purple-500 shadow-lg' : 'border-gray-200 shadow-sm'
    }`}>
      <Handle type="target" position={Position.Left} className="w-3 h-3 bg-purple-500" />

      <div className="p-4">
        <div className="flex items-center space-x-3 mb-3">
          <div className="w-8 h-8 bg-purple-500 rounded-lg flex items-center justify-center">
            <Brain className="w-4 h-4 text-white" />
          </div>
          <div>
            <h3 className="font-medium text-gray-900 text-sm">LLM (OpenAI)</h3>
            <p className="text-xs text-gray-600">AI processing</p>
          </div>
        </div>
      </div>

      <Handle type="source" position={Position.Right} className="w-3 h-3 bg-purple-500" />
    </div>
  );
};

export default LLMEngineNode;