// Router only. Keep under 60 lines. One route per folder in pages/.
import { Navigate, Route, Routes } from 'react-router';
import AppShell from './components/layout/AppShell.jsx';
import AnswersPage from './pages/Answers/AnswersPage.jsx';
import ApplicationsPage from './pages/Applications/ApplicationsPage.jsx';
import CoverLettersPage from './pages/CoverLetters/CoverLettersPage.jsx';
import DocumentsPage from './pages/Documents/DocumentsPage.jsx';
import FillPage from './pages/Fill/FillPage.jsx';
import ProfilePage from './pages/Profile/ProfilePage.jsx';

export const TABS = [
  { path: '/fill', label: 'Fill', element: <FillPage /> },
  { path: '/profile', label: 'Profile', element: <ProfilePage /> },
  { path: '/answers', label: 'Answers', element: <AnswersPage /> },
  { path: '/documents', label: 'Documents', element: <DocumentsPage /> },
  { path: '/cover-letters', label: 'Cover letters', element: <CoverLettersPage /> },
  { path: '/applications', label: 'Applications', element: <ApplicationsPage /> },
];

export default function App() {
  return (
    <AppShell tabs={TABS}>
      <Routes>
        {TABS.map((tab) => <Route key={tab.path} path={tab.path} element={tab.element} />)}
        <Route path="*" element={<Navigate to="/fill" replace />} />
      </Routes>
    </AppShell>
  );
}
