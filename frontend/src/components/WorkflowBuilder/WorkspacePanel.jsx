import React, { useCallback, useRef } from 'react';
import {
  ReactFlow,
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  addEdge,
  MarkerType,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';

import UserQueryNode from '../nodes/UserQueryNode';
import KnowledgeBaseNode from '../nodes/KnowledgeBaseNode';
import LLMEngineNode from '../nodes/LLMEngineNode';
import WebSearchNode from '../nodes/WebSearchNode';
import OutputNode from '../nodes/OutputNode';
import { DEFAULT_NODE_CONFIG } from '../../utils/constants';

const nodeTypes = {
  user_query: UserQueryNode,
  knowledge_base: KnowledgeBaseNode,
  llm_engine: LLMEngineNode,
  web_search: WebSearchNode,
  output: OutputNode,
};

const WorkspacePanel = ({ nodes, edges, onNodesChange, onEdgesChange, onNodeSelect }) => {
  const reactFlowWrapper = useRef(null);
  const [flowNodes, setFlowNodes, onFlowNodesChange] = useNodesState(nodes);
  const [flowEdges, setFlowEdges, onFlowEdgesChange] = useEdgesState(edges);

  // Sync with parent component
  React.useEffect(() => {
    setFlowNodes(nodes);
  }, [nodes, setFlowNodes]);

  React.useEffect(() => {
    setFlowEdges(edges);
  }, [edges, setFlowEdges]);

  const onConnect = useCallback(
    (params) => {
      const newEdge = {
        ...params,
        markerEnd: {
          type: MarkerType.ArrowClosed,
        },
        style: {
          strokeWidth: 2,
          stroke: '#6366f1',
        },
      };
      const updatedEdges = addEdge(newEdge, flowEdges);
      setFlowEdges(updatedEdges);
      onEdgesChange(updatedEdges);
    },
    [flowEdges, setFlowEdges, onEdgesChange]
  );

  const onDragOver = useCallback((event) => {
    event.preventDefault();
    event.dataTransfer.dropEffect = 'move';
  }, []);

  const onDrop = useCallback(
    (event) => {
      event.preventDefault();

      const type = event.dataTransfer.getData('application/reactflow');
      if (typeof type === 'undefined' || !type) {
        return;
      }

      const reactFlowBounds = reactFlowWrapper.current.getBoundingClientRect();
      const position = {
        x: event.clientX - reactFlowBounds.left - 100,
        y: event.clientY - reactFlowBounds.top - 50,
      };

      const newNode = {
        id: `${type}_${Date.now()}`,
        type,
        position,
        data: {
          config: DEFAULT_NODE_CONFIG[type] || {},
          label: getNodeLabel(type),
        },
      };

      const updatedNodes = [...flowNodes, newNode];
      setFlowNodes(updatedNodes);
      onNodesChange(updatedNodes);
    },
    [flowNodes, setFlowNodes, onNodesChange]
  );

  const getNodeLabel = (type) => {
    const labels = {
      user_query: 'User Query',
      knowledge_base: 'Knowledge Base',
      llm_engine: 'LLM (OpenAI)',
      web_search: 'Web Search',
      output: 'Output',
    };
    return labels[type] || type;
  };

  const onNodeClick = useCallback((event, node) => {
    onNodeSelect(node);
  }, [onNodeSelect]);

  const handleNodesChange = useCallback((changes) => {
    onFlowNodesChange(changes);
    // Update parent component
    const updatedNodes = flowNodes.map(node => {
      const change = changes.find(c => c.id === node.id);
      if (change && change.type !== 'remove') {
        return { ...node, ...change };
      }
      return node;
    }).filter(node => {
      const change = changes.find(c => c.id === node.id);
      return !(change && change.type === 'remove');
    });
    onNodesChange(updatedNodes);
  }, [flowNodes, onFlowNodesChange, onNodesChange]);

  const handleEdgesChange = useCallback((changes) => {
    onFlowEdgesChange(changes);
    // Update parent component  
    const updatedEdges = flowEdges.filter(edge => {
      const change = changes.find(c => c.id === edge.id);
      return !(change && change.type === 'remove');
    });
    onEdgesChange(updatedEdges);
  }, [flowEdges, onFlowEdgesChange, onEdgesChange]);

  return (
    <div className="h-full w-full" ref={reactFlowWrapper}>
      <ReactFlow
        nodes={flowNodes}
        edges={flowEdges}
        onNodesChange={handleNodesChange}
        onEdgesChange={handleEdgesChange}
        onConnect={onConnect}
        onDrop={onDrop}
        onDragOver={onDragOver}
        onNodeClick={onNodeClick}
        nodeTypes={nodeTypes}
        fitView
        className="bg-gray-50"
        minZoom={0.1}
        maxZoom={2}
      >
        <Background color="#e5e7eb" gap={20} size={1} />
        <Controls className="bg-white border border-gray-200 rounded-lg shadow-sm" />
        <MiniMap
          className="bg-white border border-gray-200 rounded-lg shadow-sm"
          nodeStrokeColor="#374151"
          nodeColor="#f3f4f6"
          maskColor="rgba(0, 0, 0, 0.1)"
        />
      </ReactFlow>
    </div>
  );
};

export default WorkspacePanel;