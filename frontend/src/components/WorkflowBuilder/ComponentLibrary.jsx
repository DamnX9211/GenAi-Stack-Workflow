import React from 'react';
import { motion } from 'framer-motion';

const ComponentLibrary = () => {
  const components = [
    {
      type: 'user_query',
      label: 'User Query',
      description: 'Entry point for user queries',
      icon: '💬',
      color: 'bg-blue-500'
    },
    {
      type: 'knowledge_base',
      label: 'Knowledge Base',
      description: 'Let LLM search info in your file',
      icon: '📚',
      color: 'bg-green-500'
    },
    {
      type: 'llm_engine',
      label: 'LLM (OpenAI)',
      description: 'Run a query with OpenAI LLM',
      icon: '🤖',
      color: 'bg-purple-500'
    },
    {
      type: 'web_search',
      label: 'Web Search',
      description: 'Search the web for information',
      icon: '🌐',
      color: 'bg-orange-500'
    },
    {
      type: 'output',
      label: 'Output',
      description: 'Output of the result nodes as text',
      icon: '📤',
      color: 'bg-red-500'
    }
  ];

  const onDragStart = (event, nodeType) => {
    event.dataTransfer.setData('application/reactflow', nodeType);
    event.dataTransfer.effectAllowed = 'move';
  };

  return (
    <div className="h-full flex flex-col">
      <div className="p-6 border-b border-gray-200">
        <h2 className="text-lg font-semibold text-gray-900 mb-2">Components</h2>
        <p className="text-sm text-gray-600">Drag & drop to get started</p>
      </div>

      <div className="flex-1 p-4 space-y-3 overflow-y-auto">
        {components.map((component) => (
          <motion.div
            key={component.type}
            draggable
            onDragStart={(event) => onDragStart(event, component.type)}
            className="group cursor-move bg-white rounded-lg border border-gray-200 p-4 hover:shadow-md hover:border-gray-300 transition-all duration-200"
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
          >
            <div className="flex items-start space-x-3">
              <div className={`w-10 h-10 ${component.color} rounded-lg flex items-center justify-center text-white text-lg flex-shrink-0`}>
                {component.icon}
              </div>
              <div className="flex-1 min-w-0">
                <h3 className="font-medium text-gray-900 text-sm group-hover:text-blue-600 transition-colors">
                  {component.label}
                </h3>
                <p className="text-xs text-gray-600 mt-1 line-clamp-2">
                  {component.description}
                </p>
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      <div className="p-4 border-t border-gray-200 bg-gray-50">
        <div className="text-xs text-gray-500 text-center">
          Drag components to canvas to build your workflow
        </div>
      </div>
    </div>
  );
};

export default ComponentLibrary;