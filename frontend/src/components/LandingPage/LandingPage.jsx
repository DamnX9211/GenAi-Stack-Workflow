import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Plus, Edit3, Trash2 } from 'lucide-react';
import toast from 'react-hot-toast';
import CreateStackModal from './CreateStackModal';
import { workflowAPI } from '../../utils/api';

const LandingPage = () => {
  const [stacks, setStacks] = useState([]);
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    loadStacks();
  }, []);

  const loadStacks = async () => {
    try {
      setLoading(true);
      const data = await workflowAPI.getWorkflows();
      setStacks(data);
    } catch (error) {
      console.error('Failed to load stacks:', error);
      toast.error('Failed to load stacks');
    } finally {
      setLoading(false);
    }
  };

  const handleCreateStack = async (stackData) => {
    try {
      const newStack = await workflowAPI.createWorkflow({
        name: stackData.name,
        description: stackData.description,
        definition: { nodes: [], edges: [] }
      });

      setStacks([...stacks, newStack]);
      setIsCreateModalOpen(false);
      toast.success('Stack created successfully!');

      // Navigate to the new stack
      navigate(`/stack/${newStack.id}`);
    } catch (error) {
      console.error('Failed to create stack:', error);
      toast.error('Failed to create stack');
    }
  };

  const handleDeleteStack = async (stackId) => {
    if (!confirm('Are you sure you want to delete this stack?')) return;

    try {
      await workflowAPI.deleteWorkflow(stackId);
      setStacks(stacks.filter(stack => stack.id !== stackId));
      toast.success('Stack deleted successfully!');
    } catch (error) {
      console.error('Failed to delete stack:', error);
      toast.error('Failed to delete stack');
    }
  };

  const stackCategories = [
    {
      title: 'Chat With AI',
      description: 'Chat with a smart AI (MySQL Version)',
      icon: '🤖',
      color: 'bg-blue-500'
    },
    {
      title: 'Content Writer',
      description: 'Helps you write content',
      icon: '✍️',
      color: 'bg-green-500'
    },
    {
      title: 'Content Summarizer',
      description: 'Helps you summarize content',
      icon: '📄',
      color: 'bg-purple-500'
    },
    {
      title: 'Information Finder',
      description: 'Helps you find relevant information',
      icon: '🔍',
      color: 'bg-orange-500'
    }
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className="w-8 h-8 bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
                <span className="text-white font-bold text-sm">AI</span>
              </div>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">GenAI Stack</h1>
                <p className="text-sm text-gray-600">MySQL Version</p>
              </div>
            </div>

            <button
              onClick={() => setIsCreateModalOpen(true)}
              className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              <Plus className="w-4 h-4" />
              <span>New Stack</span>
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">My Stacks</h2>
          <p className="text-gray-600">
            Start building your generative AI apps with MySQL backend support
          </p>
        </div>

        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {/* Sample Template Cards */}
            {stackCategories.map((category, index) => (
              <div
                key={index}
                className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 hover:shadow-md transition-shadow cursor-pointer"
                onClick={() => setIsCreateModalOpen(true)}
              >
                <div className={`w-12 h-12 ${category.color} rounded-lg flex items-center justify-center text-white text-xl mb-4`}>
                  {category.icon}
                </div>
                <h3 className="font-semibold text-gray-900 mb-2">{category.title}</h3>
                <p className="text-gray-600 text-sm mb-4">{category.description}</p>
                <button className="text-blue-600 text-sm font-medium hover:text-blue-700">
                  Use Template
                </button>
              </div>
            ))}

            {/* User Created Stacks */}
            {stacks.map((stack) => (
              <div
                key={stack.id}
                className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 hover:shadow-md transition-shadow group"
              >
                <div className="flex items-start justify-between mb-4">
                  <div className="w-12 h-12 bg-gradient-to-r from-indigo-500 to-purple-600 rounded-lg flex items-center justify-center text-white text-xl">
                    🚀
                  </div>
                  <div className="opacity-0 group-hover:opacity-100 transition-opacity flex space-x-1">
                    <button
                      onClick={() => navigate(`/stack/${stack.id}`)}
                      className="p-1.5 text-gray-400 hover:text-blue-600 hover:bg-blue-50 rounded-md transition-colors"
                      title="Edit Stack"
                    >
                      <Edit3 className="w-4 h-4" />
                    </button>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDeleteStack(stack.id);
                      }}
                      className="p-1.5 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-md transition-colors"
                      title="Delete Stack"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>

                <h3 className="font-semibold text-gray-900 mb-2">{stack.name}</h3>
                <p className="text-gray-600 text-sm mb-4 line-clamp-2">
                  {stack.description || 'No description provided'}
                </p>

                <button
                  onClick={() => navigate(`/stack/${stack.id}`)}
                  className="w-full flex items-center justify-center space-x-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors"
                >
                  <span>Edit Stack</span>
                </button>
              </div>
            ))}

            {/* Add New Stack Card */}
            <div
              onClick={() => setIsCreateModalOpen(true)}
              className="bg-white rounded-xl shadow-sm border-2 border-dashed border-gray-300 p-6 hover:border-blue-400 hover:bg-blue-50/50 transition-colors cursor-pointer flex flex-col items-center justify-center text-gray-500 hover:text-blue-600"
            >
              <Plus className="w-12 h-12 mb-4" />
              <span className="font-medium">Create New Stack</span>
              <span className="text-sm text-center mt-2">
                Build a custom workflow from scratch
              </span>
            </div>
          </div>
        )}
      </main>

      {/* Create Stack Modal */}
      <CreateStackModal
        isOpen={isCreateModalOpen}
        onClose={() => setIsCreateModalOpen(false)}
        onSubmit={handleCreateStack}
      />
    </div>
  );
};

export default LandingPage;