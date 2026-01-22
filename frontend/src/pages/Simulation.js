import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { api } from '../api/client';
import { ArrowLeft, Play, AlertCircle, TrendingUp, TrendingDown } from 'lucide-react';
import { Slider } from '../components/ui/slider';
import { Label } from '../components/ui/label';
import { Switch } from '../components/ui/switch';

const Simulation = () => {
  const { agencyId } = useParams();
  const navigate = useNavigate();
  const [agency, setAgency] = useState(null);
  const [loading, setLoading] = useState(true);
  const [simulating, setSimulating] = useState(false);
  const [simulationResult, setSimulationResult] = useState(null);

  // Simulation parameters
  const [additionalAmount, setAdditionalAmount] = useState(0);
  const [additionalCancellations, setAdditionalCancellations] = useState(0);
  const [simulateSpike, setSimulateSpike] = useState(false);

  useEffect(() => {
    loadAgencyData();
  }, [agencyId]);

  const loadAgencyData = async () => {
    try {
      const data = await api.getAgencyDecisions(agencyId);
      setAgency(data.agency);
    } catch (error) {
      console.error('Failed to load agency:', error);
    } finally {
      setLoading(false);
    }
  };

  const runSimulation = async () => {
    setSimulating(true);
    try {
      const result = await api.runSimulation({
        agency_id: agencyId,
        modified_amount: additionalAmount,
        modified_cancellations: additionalCancellations,
        simulate_spike: simulateSpike,
      });
      setSimulationResult(result);
    } catch (error) {
      console.error('Simulation failed:', error);
    } finally {
      setSimulating(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading simulation...</div>
      </div>
    );
  }

  return (
    <div data-testid="simulation-page">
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
        <h1 className="text-3xl font-bold text-gray-900">What-If Simulation</h1>
        <p className="text-gray-600 mt-1">
          {agency.name} - Test how behavior changes impact trust and decisions
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Left Column - Simulation Controls */}
        <div className="space-y-6">
          <div className="bg-white rounded-lg border border-gray-200 p-6" data-testid="simulation-controls">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Simulation Parameters</h3>

            {/* Additional Booking Amount */}
            <div className="mb-6">
              <Label htmlFor="amount-slider" className="text-sm font-medium text-gray-700">
                Additional Booking Amount: ${additionalAmount.toLocaleString()}
              </Label>
              <Slider
                id="amount-slider"
                data-testid="amount-slider"
                min={0}
                max={50000}
                step={1000}
                value={[additionalAmount]}
                onValueChange={(value) => setAdditionalAmount(value[0])}
                className="mt-2"
              />
              <p className="text-xs text-gray-500 mt-1">
                Simulate adding a new booking to test credit impact
              </p>
            </div>

            {/* Additional Cancellations */}
            <div className="mb-6">
              <Label htmlFor="cancel-slider" className="text-sm font-medium text-gray-700">
                Additional Cancellations: {additionalCancellations}
              </Label>
              <Slider
                id="cancel-slider"
                data-testid="cancellation-slider"
                min={0}
                max={10}
                step={1}
                value={[additionalCancellations]}
                onValueChange={(value) => setAdditionalCancellations(value[0])}
                className="mt-2"
              />
              <p className="text-xs text-gray-500 mt-1">
                Test impact of increased cancellation rate
              </p>
            </div>

            {/* Booking Velocity Spike */}
            <div className="mb-6">
              <div className="flex items-center justify-between">
                <div>
                  <Label htmlFor="spike-switch" className="text-sm font-medium text-gray-700">
                    Simulate Booking Velocity Spike
                  </Label>
                  <p className="text-xs text-gray-500 mt-1">
                    Add 10 rapid bookings to test velocity detection
                  </p>
                </div>
                <Switch
                  id="spike-switch"
                  data-testid="spike-switch"
                  checked={simulateSpike}
                  onCheckedChange={setSimulateSpike}
                />
              </div>
            </div>

            {/* Run Simulation Button */}
            <button
              data-testid="run-simulation-button"
              onClick={runSimulation}
              disabled={simulating}
              className="w-full flex items-center justify-center px-4 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
            >
              {simulating ? (
                <span>Running Simulation...</span>
              ) : (
                <>
                  <Play className="h-4 w-4 mr-2" />
                  Run Simulation
                </>
              )}
            </button>
          </div>

          {/* Current State */}
          <div className="bg-white rounded-lg border border-gray-200 p-6" data-testid="current-state">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Current State</h3>
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Trust Score</span>
                <span className="text-sm font-semibold text-gray-900">
                  {agency.trust_score.toFixed(1)}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Credit Used</span>
                <span className="text-sm font-semibold text-gray-900">
                  ${agency.credit_used.toLocaleString()}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Credit Limit</span>
                <span className="text-sm font-semibold text-gray-900">
                  ${agency.credit_limit.toLocaleString()}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Utilization</span>
                <span className="text-sm font-semibold text-gray-900">
                  {((agency.credit_used / agency.credit_limit) * 100).toFixed(1)}%
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column - Simulation Results */}
        <div>
          {simulationResult ? (
            <div className="space-y-6">
              {/* Impact Summary */}
              <div
                className="bg-white rounded-lg border border-gray-200 p-6"
                data-testid="simulation-result"
              >
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Simulation Results</h3>

                {/* Trust Score Impact */}
                <div className="mb-6">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-gray-700">Trust Score Impact</span>
                    <div className="flex items-center">
                      {simulationResult.impact_analysis.trust_impact >= 0 ? (
                        <TrendingUp className="h-5 w-5 text-green-500 mr-1" />
                      ) : (
                        <TrendingDown className="h-5 w-5 text-red-500 mr-1" />
                      )}
                      <span
                        className={`text-lg font-bold ${
                          simulationResult.impact_analysis.trust_impact >= 0
                            ? 'text-green-600'
                            : 'text-red-600'
                        }`}
                      >
                        {simulationResult.impact_analysis.trust_impact > 0 ? '+' : ''}
                        {simulationResult.impact_analysis.trust_impact.toFixed(2)}
                      </span>
                    </div>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">Current: {simulationResult.current.trust_score.toFixed(1)}</span>
                    <span className="text-gray-900 font-semibold">
                      Projected: {simulationResult.simulated.trust_score.toFixed(1)}
                    </span>
                  </div>
                </div>

                {/* Decision Change */}
                <div className="mb-6">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-gray-700">Decision</span>
                    {simulationResult.impact_analysis.decision_change && (
                      <AlertCircle className="h-5 w-5 text-orange-500" />
                    )}
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">
                      Current: <span className="font-semibold">{simulationResult.current.decision}</span>
                    </span>
                    <span
                      className={`font-semibold ${
                        simulationResult.impact_analysis.decision_change
                          ? 'text-orange-600'
                          : 'text-gray-900'
                      }`}
                    >
                      Projected: {simulationResult.simulated.decision}
                    </span>
                  </div>
                </div>

                {/* Utilization Impact */}
                <div className="mb-6">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-gray-700">Credit Utilization</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">
                      Current: {simulationResult.current.utilization.toFixed(1)}%
                    </span>
                    <span className="text-gray-900 font-semibold">
                      Projected: {simulationResult.simulated.utilization.toFixed(1)}%
                    </span>
                  </div>
                </div>

                {/* Risk Change */}
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-gray-700">Total Risk Score Change</span>
                    <span
                      className={`text-lg font-bold ${
                        simulationResult.impact_analysis.risk_change > 0
                          ? 'text-red-600'
                          : 'text-green-600'
                      }`}
                    >
                      {simulationResult.impact_analysis.risk_change > 0 ? '+' : ''}
                      {simulationResult.impact_analysis.risk_change.toFixed(2)}
                    </span>
                  </div>
                </div>
              </div>

              {/* Signal Comparison */}
              <div className="bg-white rounded-lg border border-gray-200 p-6" data-testid="signal-comparison">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Signal Comparison</h3>
                <div className="space-y-3">
                  {Object.entries(simulationResult.simulated.signals).map(([key, value]) => {
                    const currentSignal = simulationResult.current.signals[key];
                    const change = value.risk_score - currentSignal.risk_score;
                    return (
                      <div key={key} className="border-b border-gray-200 pb-2">
                        <div className="flex items-center justify-between">
                          <span className="text-sm font-medium text-gray-700">
                            {key.replace('_', ' ').replace(/\b\w/g, (l) => l.toUpperCase())}
                          </span>
                          <span
                            className={`text-sm font-semibold ${
                              change > 0 ? 'text-red-600' : 'text-green-600'
                            }`}
                          >
                            {currentSignal.risk_score.toFixed(0)} → {value.risk_score.toFixed(0)}
                            {change !== 0 && ` (${change > 0 ? '+' : ''}${change.toFixed(0)})`}
                          </span>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>
          ) : (
            <div className="bg-gray-50 rounded-lg border-2 border-dashed border-gray-300 p-12 text-center" data-testid="no-simulation-placeholder">
              <AlertCircle className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">No Simulation Run Yet</h3>
              <p className="text-sm text-gray-600">
                Adjust the parameters on the left and click "Run Simulation" to see the predicted impact
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Simulation;
