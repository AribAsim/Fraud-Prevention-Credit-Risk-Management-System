import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import AgencyDetail from './pages/AgencyDetail';
import TrustTimeline from './pages/TrustTimeline';
import Simulation from './pages/Simulation';
import './App.css';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="dashboard" element={<Dashboard />} />
          <Route path="agency/:agencyId" element={<AgencyDetail />} />
          <Route path="agency/:agencyId/timeline" element={<TrustTimeline />} />
          <Route path="agency/:agencyId/simulate" element={<Simulation />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
