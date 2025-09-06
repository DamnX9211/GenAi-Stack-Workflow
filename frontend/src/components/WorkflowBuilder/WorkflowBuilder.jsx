import React, { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { ArrowLeft, Save, MessageSquare } from 'lucide-react';
import toast from 'react-hot-toast';

import ComponentLibrary from './ComponentLibrary';
import WorkspacePanel from './WorkspacePanel';
import ConfigurationPanel from './ConfigurationPanel';
import ChatModal from '../Chat/ChatModal';
import { workflowAPI } from '../../utils/api';

const WorkflowBuilder = () => {
  const { stackId } = useParams();
  const navigate = useNavigate();

  const [workflow, setWorkflow] = useState(null);
  const [nodes, setNodes] = useState([]);
  const [edges, setEdges] = useState([]);
  const [selectedNode, setSelectedNode] = useState(null);
  const [isChatOpen, setIsChatOpen] = useState(false);
  const [isValid, setIsValid] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadWorkflow();
  }, [stackId]);

  const loadWorkflow = async () => {
    try {
      setLoading(true);
      const data = await workflowAPI.getWorkflow(stackId);
      setWorkflow(data);

      if (data.definition) {
        setNodes(data.definition.nodes || []);
        setEdges(data.definition.edges || []);
      }
    } catch (error) {
      console.error('Failed to load workflow:', error);
      toast.error('Failed to load workflow');
    } finally {
      setLoading(false);
    }
  };

  const saveWorkflow = async () => {
    try {
      const definition = { nodes, edges };
      await workflowAPI.updateWorkflow(stackId, { definition });
      toast.success('Workflow saved successfully!');
    } catch (error) {
      console.error('Failed to save workflow:', error);
      toast.error('Failed to save workflow');
    }
  };

  const validateWorkflow = useCallback(async () => {
    try {
      const definition = { nodes, edges };
      const validation = await workflowAPI.validateWorkflow(definition);
      setIsValid(validation.valid);

      if (!validation.valid) {
        toast.error(`Validation failed: ${validation.errors.join(', ')}`);
      }

      return validation.valid;
    } catch (error) {
      console.error('Validation error:', error);
      setIsValid(false);
      return false;
    }
  }, [nodes, edges]);

  useEffect(() => {
    validateWorkflow();
  }, [validateWorkflow]);

  const handleChatWithStack = async () => {
    const valid = await validateWorkflow();
    if (valid) {
      setIsChatOpen(true);
    } else {
      toast.error('Please fix validation errors before chatting');
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="h-screen flex flex-col bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <button
              onClick={() => navigate('/')}
              className="p-1 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-md transition-colors"
            >
              <ArrowLeft className="w-5 h-5" />
            </button>

            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
                <span className="text-white font-bold text-sm">AI</span>
              </div>
              <div>
                <h1 className="font-semibold text-gray-900">GenAI Stack (MySQL)</h1>
                <p className="text-sm text-gray-600">{workflow?.name}</p>
              </div>
            </div>
          </div>

          <div className="flex items-center space-x-3">
            <div className="text-sm text-gray-500">
              {isValid ? (
                <span className="text-green-600">✓ Valid workflow</span>
              ) : (
                <span className="text-red-600">⚠ Invalid workflow</span>
              )}
            </div>

            <button
              onClick={saveWorkflow}
              className="flex items-center space-x-2 px-4 py-2 text-gray-700 bg-gray-100 rounded-lg hover:bg-gray-200 transition-colors"
            >
              <Save className="w-4 h-4" />
              <span>Save</span>
            </button>

            <button
              onClick={handleChatWithStack}
              disabled={!isValid}
              className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              <MessageSquare className="w-4 h-4" />
              <span>Chat with Stack</span>
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="flex-1 flex overflow-hidden">
        {/* Component Library */}
        <div className="w-80 bg-white border-r border-gray-200">
          <ComponentLibrary />
        </div>

        {/* Workspace */}
        <div className="flex-1 relative">
          <WorkspacePanel
            nodes={nodes}
            edges={edges}
            onNodesChange={setNodes}
            onEdgesChange={setEdges}
            onNodeSelect={setSelectedNode}
          />
        </div>

        {/* Configuration Panel */}
        {selectedNode && (
          <div className="w-80 bg-white border-l border-gray-200">
            <ConfigurationPanel
              node={selectedNode}
              onNodeUpdate={(updatedNode) => {
                setNodes(nodes.map(n => n.id === updatedNode.id ? updatedNode : n));
              }}
              onClose={() => setSelectedNode(null)}
            />
          </div>
        )}
      </div>

      {/* Chat Modal */}
      {isChatOpen && workflow && (
        <ChatModal
          workflow={workflow}
          onClose={() => setIsChatOpen(false)}
        />
      )}
    </div>
  );
};

export default WorkflowBuilder;