import React, { useEffect, useState } from 'react';
import { useAuth } from './context/AuthContext';
import DashboardLayout from './layouts/DashboardLayout';
import AuthPage from './pages/AuthPage';
import DashboardPage from './pages/DashboardPage';
import ProjectsPage from './pages/ProjectsPage';
import ProgressPage from './pages/ProgressPage';
import MaterialsPage from './pages/MaterialsPage';
import LabourPage from './pages/LabourPage';
import ImageAnalysisPage from './pages/ImageAnalysisPage';
import CostEstimationPage from './pages/CostEstimationPage';
import DelayPredictionPage from './pages/DelayPredictionPage';
import DocumentsPage from './pages/DocumentsPage';
import ChatbotPage from './pages/ChatbotPage';
import ReportsPage from './pages/ReportsPage';
import { api } from './services/api';

const PAGE_TITLES = {
  dashboard: 'Admin Dashboard',
  projects: 'Project Management',
  progress: 'Construction Progress Monitoring',
  materials: 'Material Management',
  labour: 'Labour & Attendance Management',
  'image-analysis': 'AI Construction Image Analysis',
  'cost-estimation': 'AI Construction Cost Estimation',
  'delay-prediction': 'Project Delay Prediction',
  documents: 'Document Intelligence',
  chatbot: 'Construction AI Assistant',
  reports: 'PDF Report Generation',
};

export default function App() {
  const { user } = useAuth();
  const [activePage, setActivePage] = useState('dashboard');
  const [systemStatus, setSystemStatus] = useState(null);

  useEffect(() => {
    api.health().then(setSystemStatus).catch(() => {});
  }, [user]);

  if (!user) {
    return <AuthPage />;
  }

  const renderPage = () => {
    switch (activePage) {
      case 'projects': return <ProjectsPage />;
      case 'progress': return <ProgressPage />;
      case 'materials': return <MaterialsPage />;
      case 'labour': return <LabourPage />;
      case 'image-analysis': return <ImageAnalysisPage />;
      case 'cost-estimation': return <CostEstimationPage />;
      case 'delay-prediction': return <DelayPredictionPage />;
      case 'documents': return <DocumentsPage />;
      case 'chatbot': return <ChatbotPage />;
      case 'reports': return <ReportsPage />;
      case 'dashboard':
      default:
        return <DashboardPage onNavigate={setActivePage} />;
    }
  };

  return (
    <DashboardLayout
      activePage={activePage}
      onNavigate={setActivePage}
      pageTitle={PAGE_TITLES[activePage] || 'ConstructAI'}
      systemStatus={systemStatus}
    >
      {renderPage()}
    </DashboardLayout>
  );
}
