import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../api/client';
import TrustScoreBadge from '../components/TrustScoreBadge';
import CreditMeter from '../components/CreditMeter';
import { ArrowRight, TrendingUp, AlertTriangle, Building2 } from 'lucide-react';

const Dashboard = () => {
  const [agencies, setAgencies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');
  const navigate = useNavigate();

  useEffect(() => {
    loadAgencies();
  }, []);

  const loadAgencies = async () => {
    try {
      const data = await api.getAgencies();
      setAgencies(data.agencies || []);
    } catch (error) {
      console.error('Failed to load agencies:', error);
    } finally {
      setLoading(false);
    }
  };

  const getRiskCategory = (trustScore) => {
    if (trustScore >= 70) return 'low';
    if (trustScore >= 40) return 'medium';
    return 'high';
  };

  const filteredAgencies = agencies.filter((agency) => {
    if (filter === 'all') return true;
    return getRiskCategory(agency.trust_score) === filter;
  });

  const stats = {
    total: agencies.length,
    lowRisk: agencies.filter((a) => getRiskCategory(a.trust_score) === 'low').length,
    mediumRisk: agencies.filter((a) => getRiskCategory(a.trust_score) === 'medium').length,
    highRisk: agencies.filter((a) => getRiskCategory(a.trust_score) === 'high').length,
    totalCredit: agencies.reduce((sum, a) => sum + a.credit_limit, 0),
    totalUsed: agencies.reduce((sum, a) => sum + a.credit_used, 0),
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading agencies...</div>
      </div>
    );
  }

  return (
    <div data-testid="dashboard-page">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Risk Operations Dashboard</h1>
        <p className="text-gray-600 mt-2">Monitor credit risk and trust scores across all agencies</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <div className="bg-white rounded-lg border border-gray-200 p-6" data-testid="stat-total-agencies">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Total Agencies</p>
              <p className="text-3xl font-bold text-gray-900 mt-1">{stats.total}</p>
            </div>
            <Building2 className="h-10 w-10 text-blue-500" />
          </div>
        </div>

        <div className="bg-white rounded-lg border border-gray-200 p-6" data-testid="stat-low-risk">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Low Risk</p>
              <p className="text-3xl font-bold text-green-600 mt-1">{stats.lowRisk}</p>
            </div>
            <TrendingUp className="h-10 w-10 text-green-500" />
          </div>
        </div>

        <div className="bg-white rounded-lg border border-gray-200 p-6" data-testid="stat-medium-risk">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Medium Risk</p>
              <p className="text-3xl font-bold text-yellow-600 mt-1">{stats.mediumRisk}</p>
            </div>
            <AlertTriangle className="h-10 w-10 text-yellow-500" />
          </div>
        </div>

        <div className="bg-white rounded-lg border border-gray-200 p-6" data-testid="stat-high-risk">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">High Risk</p>
              <p className="text-3xl font-bold text-red-600 mt-1">{stats.highRisk}</p>
            </div>
            <AlertTriangle className="h-10 w-10 text-red-500" />
          </div>
        </div>
      </div>

      {/* Filter Tabs */}
      <div className="bg-white rounded-lg border border-gray-200 mb-6">
        <div className="flex space-x-1 p-2">
          {[
            { key: 'all', label: 'All Agencies' },
            { key: 'high', label: 'High Risk' },
            { key: 'medium', label: 'Medium Risk' },
            { key: 'low', label: 'Low Risk' },
          ].map((tab) => (
            <button
              key={tab.key}
              data-testid={`filter-${tab.key}`}
              onClick={() => setFilter(tab.key)}
              className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                filter === tab.key
                  ? 'bg-blue-100 text-blue-700'
                  : 'text-gray-600 hover:bg-gray-100'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Agencies Table */}
      <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200" data-testid="agencies-table">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Agency Name
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Trust Score
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Credit Utilization
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Bookings
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {filteredAgencies.map((agency) => (
                <tr
                  key={agency.id}
                  data-testid={`agency-row-${agency.id}`}
                  className="hover:bg-gray-50 cursor-pointer"
                  onClick={() => navigate(`/agency/${agency.id}`)}
                >
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm font-medium text-gray-900">{agency.name}</div>
                    <div className="text-xs text-gray-500">ID: {agency.id.slice(0, 8)}</div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <TrustScoreBadge score={agency.trust_score} />
                  </td>
                  <td className="px-6 py-4">
                    <div className="w-48">
                      <CreditMeter
                        creditLimit={agency.credit_limit}
                        creditUsed={agency.credit_used}
                      />
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-900">{agency.total_bookings} confirmed</div>
                    <div className="text-xs text-gray-500">
                      {agency.total_cancellations} cancelled, {agency.total_disputes} disputed
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span
                      className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                        agency.status === 'active'
                          ? 'bg-green-100 text-green-800'
                          : agency.status === 'review'
                          ? 'bg-yellow-100 text-yellow-800'
                          : 'bg-red-100 text-red-800'
                      }`}
                    >
                      {agency.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                    <button
                      data-testid={`view-agency-${agency.id}`}
                      onClick={(e) => {
                        e.stopPropagation();
                        navigate(`/agency/${agency.id}`);
                      }}
                      className="text-blue-600 hover:text-blue-900 inline-flex items-center"
                    >
                      View Details
                      <ArrowRight className="ml-1 h-4 w-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
