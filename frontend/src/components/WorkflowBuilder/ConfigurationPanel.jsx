import React, { useState } from 'react';
import { X, Upload, Eye, EyeOff } from 'lucide-react';

const ConfigurationPanel = ({ node, onNodeUpdate, onClose }) => {
  const [config, setConfig] = useState(node.data.config || {});
  const [showApiKey, setShowApiKey] = useState(false);

  const updateConfig = (key, value) => {
    const newConfig = { ...config, [key]: value };
    setConfig(newConfig);

    const updatedNode = {
      ...node,
      data: {
        ...node.data,
        config: newConfig
      }
    };
    onNodeUpdate(updatedNode);
  };

  const getNodeTitle = () => {
    const titles = {
      user_query: 'User Query Configuration',
      knowledge_base: 'Knowledge Base Configuration',
      llm_engine: 'LLM Engine Configuration',
      web_search: 'Web Search Configuration',
      output: 'Output Configuration',
    };
    return titles[node.type] || 'Node Configuration';
  };

  return (
    <div className="h-full flex flex-col bg-white">
      <div className="flex items-center justify-between p-4 border-b border-gray-200">
        <h2 className="text-lg font-semibold text-gray-900">{getNodeTitle()}</h2>
        <button
          onClick={onClose}
          className="p-1 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      <div className="flex-1 p-4 overflow-y-auto">
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Configuration
            </label>
            <p className="text-sm text-gray-600">
              Configure your {node.type.replace('_', ' ')} component settings here.
            </p>
            <p className="text-xs text-blue-600 mt-2">
              ⚡ Running on MySQL backend
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ConfigurationPanel;