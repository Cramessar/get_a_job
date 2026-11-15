// Router only. Keep under 60 lines. One route per folder in pages/.
import { Navigate, Route, Routes } from 'react-router';
import AppShell from './components/layout/AppShell.jsx';
import AnswersPage from './pages/Answers/AnswersPage.jsx';
import AssistantPage from './pages/Assistant/AssistantPage.jsx';
import ApplicationsPage from './pages/Applications/ApplicationsPage.jsx';
import CoverLettersPage from './pages/CoverLetters/CoverLettersPage.jsx';
import DocumentsPage from './pages/Documents/DocumentsPage.jsx';
import FillPage from './pages/Fill/FillPage.jsx';
import ProfilePage from './pages/Profile/ProfilePage.jsx';
import GettingStartedPage from './pages/GettingStarted/GettingStartedPage.jsx';

export const TABS = [
  { path: '/getting-started', label: 'Getting started', icon: 'check', element: <GettingStartedPage /> },
  { path: '/fill', label: 'Apply', icon: 'apply', element: <FillPage /> },
  { path: '/profile', label: 'Profile', icon: 'profile', element: <ProfilePage /> },
  { path: '/answers', label: 'Saved answers', icon: 'answers', element: <AnswersPage /> },
  { path: '/documents', label: 'Documents', icon: 'documents', element: <DocumentsPage /> },
  { path: '/cover-letters', label: 'Cover letters', icon: 'letter', element: <CoverLettersPage /> },
  { path: '/assistant', label: 'AI assistant', icon: 'spark', element: <AssistantPage /> },
  { path: '/applications', label: 'Applications', icon: 'applications', element: <ApplicationsPage /> },
];

export default function App() {
  return (
    <AppShell tabs={TABS}>
      <Routes>
        {TABS.map((tab) => <Route key={tab.path} path={tab.path} element={tab.element} />)}
        <Route path="*" element={<Navigate to="/getting-started" replace />} />
      </Routes>
    </AppShell>
  );
}

