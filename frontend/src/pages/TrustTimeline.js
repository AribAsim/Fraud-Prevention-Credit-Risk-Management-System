import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { api } from '../api/client';
import { ArrowLeft, TrendingUp, TrendingDown } from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const TrustTimeline = () => {
  const { agencyId } = useParams();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadTrustHistory();
  }, [agencyId]);

  const loadTrustHistory = async () => {
    try {
      const trustData = await api.getAgencyTrust(agencyId);
      setData(trustData);
    } catch (error) {
      console.error('Failed to load trust history:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading trust timeline...</div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500">Trust data not available</p>
      </div>
    );
  }

  const { agency, history } = data;

  // Prepare chart data (reverse to show chronological order)
  const chartData = [...history]
    .reverse()
    .map((entry) => ({
      timestamp: new Date(entry.timestamp).toLocaleDateString(),
      trust_score: entry.trust_score,
    }));

  return (
    <div data-testid="trust-timeline-page">
      {/* Header */}
      <div className="mb-6">
        <button
          data-testid="back-button"
          onClick={() => navigate(`/agency/${agencyId}`)}
          className="flex items-center text-gray-600 hover:text-gray-900 mb-4"
        >
          <ArrowLeft className="h-4 w-4 mr-2" />
          Back to Agency Details
        </button>
        <h1 className="text-3xl font-bold text-gray-900">Trust Score Timeline</h1>
        <p className="text-gray-600 mt-1">{agency.name}</p>
      </div>

      {/* Current Trust Score */}
      <div className="bg-white rounded-lg border border-gray-200 p-6 mb-6" data-testid="current-trust-card">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-sm font-medium text-gray-600">Current Trust Score</h3>
            <p className="text-4xl font-bold text-gray-900 mt-2">{agency.trust_score.toFixed(1)}</p>
          </div>
          <div className="text-right">
            <h3 className="text-sm font-medium text-gray-600">Total Events</h3>
            <p className="text-4xl font-bold text-gray-900 mt-2">{history.length}</p>
          </div>
        </div>
      </div>

      {/* Trust Score Chart */}
      <div className="bg-white rounded-lg border border-gray-200 p-6 mb-6" data-testid="trust-chart">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Trust Score Evolution</h3>
        <ResponsiveContainer width="100%" height={350}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="timestamp" />
            <YAxis domain={[0, 100]} />
            <Tooltip />
            <Legend />
            <Line
              type="monotone"
              dataKey="trust_score"
              stroke="#3b82f6"
              strokeWidth={2}
              dot={{ r: 4 }}
              name="Trust Score"
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Event History */}
      <div className="bg-white rounded-lg border border-gray-200" data-testid="event-history">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">Event-by-Event History</h3>
        </div>
        <div className="divide-y divide-gray-200">
          {history.map((event, index) => (
            <div
              key={event.id}
              data-testid={`event-${index}`}
              className="px-6 py-4 hover:bg-gray-50"
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center">
                    {event.change > 0 ? (
                      <TrendingUp className="h-5 w-5 text-green-500 mr-2" />
                    ) : (
                      <TrendingDown className="h-5 w-5 text-red-500 mr-2" />
                    )}
                    <span className="text-sm font-medium text-gray-900">
                      Trust Score: {event.trust_score.toFixed(1)}
                    </span>
                    <span
                      className={`ml-3 text-sm font-semibold ${
                        event.change > 0 ? 'text-green-600' : 'text-red-600'
                      }`}
                    >
                      {event.change > 0 ? '+' : ''}
                      {event.change.toFixed(2)}
                    </span>
                  </div>
                  <p className="text-sm text-gray-600 mt-1">{event.reason}</p>
                  <p className="text-xs text-gray-400 mt-1">
                    {new Date(event.timestamp).toLocaleString()}
                  </p>
                </div>
              </div>

              {/* Signal breakdown for this event */}
              {event.signals && Object.keys(event.signals).length > 0 && (
                <div className="mt-3 pl-7">
                  <div className="text-xs font-medium text-gray-500 mb-1">Signal Contributions:</div>
                  <div className="grid grid-cols-2 gap-2">
                    {Object.entries(event.signals).map(([key, value]) => (
                      <div key={key} className="text-xs text-gray-600">
                        <span className="font-medium">
                          {key.replace('_', ' ').replace(/\b\w/g, (l) => l.toUpperCase())}:
                        </span>{' '}
                        {value.risk_score?.toFixed(1) || 0}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default TrustTimeline;
