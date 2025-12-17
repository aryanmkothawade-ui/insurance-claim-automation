import React, { useState, useEffect } from 'react';
import { Camera, FileText, Shield, TrendingUp, AlertCircle, CheckCircle, Clock, Upload, LogOut, BarChart3, Users, FileCheck } from 'lucide-react';

// API Configuration
const API_BASE = 'http://localhost:8000';

// Auth Context
const AuthContext = React.createContext(null);

// API Service
const api = {
  setToken: (token) => {
    localStorage.setItem('token', token);
  },
  getToken: () => localStorage.getItem('token'),
  clearToken: () => localStorage.removeItem('token'),
  
  async request(endpoint, options = {}) {
    const token = this.getToken();
    const headers = {
      'Content-Type': 'application/json',
      ...(token && { 'Authorization': `Bearer ${token}` }),
      ...options.headers,
    };
    
    const response = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      headers,
    });
    
    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Request failed' }));
      throw new Error(error.detail || 'Request failed');
    }
    
    return response.json();
  },
  
  async login(email, password) {
    const data = await this.request('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    this.setToken(data.token);
    return data;
  },
  
  async register(userData) {
    const data = await this.request('/auth/register', {
      method: 'POST',
      body: JSON.stringify(userData),
    });
    this.setToken(data.token);
    return data;
  },
  
  async getMe() {
    return this.request('/auth/me');
  },
  
  async getMyClaims() {
    return this.request('/claims/my-claims');
  },
  
  async createClaim(claimData) {
    return this.request('/claims/create', {
      method: 'POST',
      body: JSON.stringify(claimData),
    });
  },
  
  async uploadDocument(claimId, file) {
    const formData = new FormData();
    formData.append('file', file);
    
    const token = this.getToken();
    const response = await fetch(`${API_BASE}/claims/${claimId}/upload-document`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${token}` },
      body: formData,
    });
    
    if (!response.ok) throw new Error('Upload failed');
    return response.json();
  },
  
  async processClaim(claimId) {
    return this.request(`/claims/${claimId}/process`, { method: 'POST' });
  },
  
  async getStats() {
    return this.request('/stats/dashboard');
  },
};

// Landing Page
const LandingPage = ({ onGetStarted }) => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-900 via-blue-800 to-indigo-900 text-white">
      {/* Hero Section */}
      <div className="container mx-auto px-6 py-20">
        <div className="text-center mb-16">
          <h1 className="text-6xl font-bold mb-6 bg-clip-text text-transparent bg-gradient-to-r from-blue-200 to-cyan-200">
            Smart Insurance Claims
          </h1>
          <p className="text-2xl text-blue-200 mb-8">
            Process claims in 60 seconds with AI-powered automation
          </p>
          <button
            onClick={onGetStarted}
            className="bg-cyan-500 hover:bg-cyan-600 text-white px-8 py-4 rounded-lg text-lg font-semibold transition-all transform hover:scale-105"
          >
            Get Started →
          </button>
        </div>

        {/* Features */}
        <div className="grid md:grid-cols-3 gap-8 mt-20">
          <div className="bg-white/10 backdrop-blur-lg rounded-xl p-8 hover:bg-white/20 transition-all">
            <Camera className="w-12 h-12 text-cyan-400 mb-4" />
            <h3 className="text-xl font-bold mb-3">AI Vision</h3>
            <p className="text-blue-200">
              Upload photos of damage or medical bills. Our AI instantly assesses and processes your claim.
            </p>
          </div>
          
          <div className="bg-white/10 backdrop-blur-lg rounded-xl p-8 hover:bg-white/20 transition-all">
            <Shield className="w-12 h-12 text-green-400 mb-4" />
            <h3 className="text-xl font-bold mb-3">Fraud Detection</h3>
            <p className="text-blue-200">
              Advanced ML algorithms detect fraud with 92% accuracy, protecting both insurers and honest claimants.
            </p>
          </div>
          
          <div className="bg-white/10 backdrop-blur-lg rounded-xl p-8 hover:bg-white/20 transition-all">
            <TrendingUp className="w-12 h-12 text-purple-400 mb-4" />
            <h3 className="text-xl font-bold mb-3">Real-Time Tracking</h3>
            <p className="text-blue-200">
              Track your claim status live with transparent timeline and instant notifications.
            </p>
          </div>
        </div>

        {/* Stats */}
        <div className="grid md:grid-cols-4 gap-6 mt-16 text-center">
          <div className="bg-white/10 backdrop-blur-lg rounded-xl p-6">
            <div className="text-4xl font-bold text-cyan-400">2 min</div>
            <div className="text-blue-200 mt-2">Average Processing</div>
          </div>
          <div className="bg-white/10 backdrop-blur-lg rounded-xl p-6">
            <div className="text-4xl font-bold text-green-400">92%</div>
            <div className="text-blue-200 mt-2">Fraud Detection</div>
          </div>
          <div className="bg-white/10 backdrop-blur-lg rounded-xl p-6">
            <div className="text-4xl font-bold text-purple-400">40x</div>
            <div className="text-blue-200 mt-2">Faster Than Manual</div>
          </div>
          <div className="bg-white/10 backdrop-blur-lg rounded-xl p-6">
            <div className="text-4xl font-bold text-yellow-400">4.8★</div>
            <div className="text-blue-200 mt-2">User Rating</div>
          </div>
        </div>
      </div>
    </div>
  );
};

// Auth Pages
const AuthPage = ({ onLogin }) => {
  const [isLogin, setIsLogin] = useState(true);
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    full_name: '',
    phone: '',
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      if (isLogin) {
        const data = await api.login(formData.email, formData.password);
        onLogin(data.user);
      } else {
        const data = await api.register({
          email: formData.email,
          password: formData.password,
          full_name: formData.full_name,
          phone: formData.phone,
          role: 'user',
        });
        onLogin(data.user);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-900 to-indigo-900 flex items-center justify-center p-6">
      <div className="bg-white rounded-2xl shadow-2xl p-8 max-w-md w-full">
        <h2 className="text-3xl font-bold text-gray-800 mb-6 text-center">
          {isLogin ? 'Welcome Back' : 'Create Account'}
        </h2>

        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          {!isLogin && (
            <>
              <input
                type="text"
                placeholder="Full Name"
                value={formData.full_name}
                onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                required
              />
              <input
                type="tel"
                placeholder="Phone Number"
                value={formData.phone}
                onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                required
              />
            </>
          )}
          
          <input
            type="email"
            placeholder="Email"
            value={formData.email}
            onChange={(e) => setFormData({ ...formData, email: e.target.value })}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            required
          />
          
          <input
            type="password"
            placeholder="Password"
            value={formData.password}
            onChange={(e) => setFormData({ ...formData, password: e.target.value })}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            required
          />

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white py-3 rounded-lg font-semibold transition-colors disabled:opacity-50"
          >
            {loading ? 'Processing...' : isLogin ? 'Login' : 'Register'}
          </button>
        </form>

        <div className="mt-6 text-center">
          <button
            onClick={() => setIsLogin(!isLogin)}
            className="text-blue-600 hover:underline"
          >
            {isLogin ? "Don't have an account? Register" : 'Already have an account? Login'}
          </button>
        </div>
      </div>
    </div>
  );
};

// Dashboard
const Dashboard = ({ user, onLogout }) => {
  const [activeTab, setActiveTab] = useState('overview');
  const [claims, setClaims] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [claimsData, statsData] = await Promise.all([
        api.getMyClaims(),
        api.getStats(),
      ]);
      setClaims(claimsData.claims);
      setStats(statsData);
    } catch (err) {
      console.error('Error loading data:', err);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      submitted: 'bg-blue-100 text-blue-800',
      ai_processing: 'bg-purple-100 text-purple-800',
      under_review: 'bg-yellow-100 text-yellow-800',
      approved: 'bg-green-100 text-green-800',
      rejected: 'bg-red-100 text-red-800',
      paid: 'bg-emerald-100 text-emerald-800',
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-xl text-gray-600">Loading...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-6 py-4 flex justify-between items-center">
          <div className="flex items-center space-x-4">
            <Shield className="w-8 h-8 text-blue-600" />
            <h1 className="text-2xl font-bold text-gray-800">SmartClaim</h1>
          </div>
          <div className="flex items-center space-x-4">
            <span className="text-gray-600">{user.full_name}</span>
            <button
              onClick={onLogout}
              className="flex items-center space-x-2 text-red-600 hover:text-red-700"
            >
              <LogOut className="w-5 h-5" />
              <span>Logout</span>
            </button>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <div className="bg-white border-b">
        <div className="container mx-auto px-6">
          <div className="flex space-x-8">
            <button
              onClick={() => setActiveTab('overview')}
              className={`py-4 px-2 border-b-2 font-medium transition-colors ${
                activeTab === 'overview'
                  ? 'border-blue-600 text-blue-600'
                  : 'border-transparent text-gray-600 hover:text-gray-800'
              }`}
            >
              Overview
            </button>
            <button
              onClick={() => setActiveTab('new-claim')}
              className={`py-4 px-2 border-b-2 font-medium transition-colors ${
                activeTab === 'new-claim'
                  ? 'border-blue-600 text-blue-600'
                  : 'border-transparent text-gray-600 hover:text-gray-800'
              }`}
            >
              New Claim
            </button>
            <button
              onClick={() => setActiveTab('my-claims')}
              className={`py-4 px-2 border-b-2 font-medium transition-colors ${
                activeTab === 'my-claims'
                  ? 'border-blue-600 text-blue-600'
                  : 'border-transparent text-gray-600 hover:text-gray-800'
              }`}
            >
              My Claims
            </button>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="container mx-auto px-6 py-8">
        {activeTab === 'overview' && (
          <div>
            {/* Stats Cards */}
            <div className="grid md:grid-cols-4 gap-6 mb-8">
              <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
                <div className="flex justify-between items-start mb-4">
                  <FileText className="w-10 h-10 text-blue-600" />
                  <span className="text-3xl font-bold text-gray-800">{stats?.total_claims || 0}</span>
                </div>
                <p className="text-gray-600 font-medium">Total Claims</p>
              </div>

              <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
                <div className="flex justify-between items-start mb-4">
                  <CheckCircle className="w-10 h-10 text-green-600" />
                  <span className="text-3xl font-bold text-gray-800">{stats?.approved_claims || 0}</span>
                </div>
                <p className="text-gray-600 font-medium">Approved</p>
              </div>

              <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
                <div className="flex justify-between items-start mb-4">
                  <Clock className="w-10 h-10 text-yellow-600" />
                  <span className="text-3xl font-bold text-gray-800">{stats?.pending_claims || 0}</span>
                </div>
                <p className="text-gray-600 font-medium">Pending</p>
              </div>

              <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
                <div className="flex justify-between items-start mb-4">
                  <AlertCircle className="w-10 h-10 text-red-600" />
                  <span className="text-3xl font-bold text-gray-800">{stats?.rejected_claims || 0}</span>
                </div>
                <p className="text-gray-600 font-medium">Rejected</p>
              </div>
            </div>

            {/* Recent Claims */}
            <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
              <h2 className="text-xl font-bold text-gray-800 mb-4">Recent Claims</h2>
              {claims.length === 0 ? (
                <p className="text-gray-600 text-center py-8">No claims yet. Create your first claim!</p>
              ) : (
                <div className="space-y-3">
                  {claims.slice(0, 5).map((claim) => (
                    <div
                      key={claim.claim_id}
                      className="flex items-center justify-between p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
                    >
                      <div>
                        <p className="font-medium text-gray-800">{claim.claim_type.toUpperCase()} - ${claim.claim_amount}</p>
                        <p className="text-sm text-gray-600">{claim.claim_id}</p>
                      </div>
                      <span className={`px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(claim.status)}`}>
                        {claim.status.replace('_', ' ')}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {activeTab === 'new-claim' && <NewClaimForm onSuccess={loadData} />}
        {activeTab === 'my-claims' && <ClaimsList claims={claims} onRefresh={loadData} />}
      </div>
    </div>
  );
};

// New Claim Form
const NewClaimForm = ({ onSuccess }) => {
  const [step, setStep] = useState(1);
  const [formData, setFormData] = useState({
    claim_type: 'health',
    policy_number: '',
    incident_date: '',
    description: '',
    claim_amount: '',
  });
  const [claimId, setClaimId] = useState(null);
  const [file, setFile] = useState(null);
  const [processing, setProcessing] = useState(false);
  const [result, setResult] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setProcessing(true);

    try {
      const claim = await api.createClaim(formData);
      setClaimId(claim.claim_id);
      setStep(2);
    } catch (err) {
      alert('Error creating claim: ' + err.message);
    } finally {
      setProcessing(false);
    }
  };

  const handleFileUpload = async () => {
    if (!file) return;
    setProcessing(true);

    try {
      await api.uploadDocument(claimId, file);
      setStep(3);
      
      // Trigger AI processing
      const processResult = await api.processClaim(claimId);
      setResult(processResult);
      
      setTimeout(() => {
        onSuccess();
      }, 2000);
    } catch (err) {
      alert('Error uploading file: ' + err.message);
    } finally {
      setProcessing(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      <div className="bg-white rounded-xl shadow-sm p-8 border border-gray-200">
        {/* Progress Steps */}
        <div className="flex items-center justify-between mb-8">
          {[1, 2, 3].map((s) => (
            <div key={s} className="flex items-center">
              <div
                className={`w-10 h-10 rounded-full flex items-center justify-center font-bold ${
                  s <= step ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-600'
                }`}
              >
                {s}
              </div>
              {s < 3 && <div className={`h-1 w-20 ${s < step ? 'bg-blue-600' : 'bg-gray-200'}`} />}
            </div>
          ))}
        </div>

        {step === 1 && (
          <form onSubmit={handleSubmit} className="space-y-4">
            <h2 className="text-2xl font-bold text-gray-800 mb-6">Claim Details</h2>
            
            <div>
              <label className="block text-gray-700 font-medium mb-2">Claim Type</label>
              <select
                value={formData.claim_type}
                onChange={(e) => setFormData({ ...formData, claim_type: e.target.value })}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
              >
                <option value="health">Health Insurance</option>
                <option value="vehicle">Vehicle Insurance</option>
              </select>
            </div>

            <div>
              <label className="block text-gray-700 font-medium mb-2">Policy Number</label>
              <input
                type="text"
                value={formData.policy_number}
                onChange={(e) => setFormData({ ...formData, policy_number: e.target.value })}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>

            <div>
              <label className="block text-gray-700 font-medium mb-2">Incident Date</label>
              <input
                type="date"
                value={formData.incident_date}
                onChange={(e) => setFormData({ ...formData, incident_date: e.target.value })}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>

            <div>
              <label className="block text-gray-700 font-medium mb-2">Claim Amount ($)</label>
              <input
                type="number"
                value={formData.claim_amount}
                onChange={(e) => setFormData({ ...formData, claim_amount: e.target.value })}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>

            <div>
              <label className="block text-gray-700 font-medium mb-2">Description</label>
              <textarea
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                rows="4"
                required
              />
            </div>

            <button
              type="submit"
              disabled={processing}
              className="w-full bg-blue-600 hover:bg-blue-700 text-white py-3 rounded-lg font-semibold transition-colors disabled:opacity-50"
            >
              {processing ? 'Creating...' : 'Continue →'}
            </button>
          </form>
        )}

        {step === 2 && (
          <div className="space-y-6">
            <h2 className="text-2xl font-bold text-gray-800">Upload Documents</h2>
            
            <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
              <Upload className="w-16 h-16 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-600 mb-4">
                {file ? file.name : 'Upload medical bill or accident photo'}
              </p>
              <input
                type="file"
                accept="image/*"
                onChange={(e) => setFile(e.target.files[0])}
                className="hidden"
                id="file-upload"
              />
              <label
                htmlFor="file-upload"
                className="inline-block bg-gray-200 hover:bg-gray-300 text-gray-800 px-6 py-2 rounded-lg cursor-pointer"
              >
                Choose File
              </label>
            </div>

            <button
              onClick={handleFileUpload}
              disabled={!file || processing}
              className="w-full bg-blue-600 hover:bg-blue-700 text-white py-3 rounded-lg font-semibold transition-colors disabled:opacity-50"
            >
              {processing ? 'Processing with AI...' : 'Upload & Process'}
            </button>
          </div>
        )}

        {step === 3 && result && (
          <div className="space-y-6">
            <div className="text-center">
              <CheckCircle className="w-20 h-20 text-green-600 mx-auto mb-4" />
              <h2 className="text-2xl font-bold text-gray-800 mb-2">Claim Processed!</h2>
              <p className="text-gray-600">Your claim has been analyzed by our AI system</p>
            </div>

            <div className="bg-gray-50 rounded-lg p-6 space-y-4">
              <div className="flex justify-between items-center">
                <span className="text-gray-700 font-medium">Fraud Risk Score:</span>
                <span className={`text-2xl font-bold ${
                  result.fraud_score < 30 ? 'text-green-600' : 
                  result.fraud_score < 60 ? 'text-yellow-600' : 'text-red-600'
                }`}>
                  {result.fraud_score}/100
                </span>
              </div>
              
              <div className="flex justify-between items-center">
                <span className="text-gray-700 font-medium">Status:</span>
                <span className={`px-4 py-1 rounded-full font-semibold ${
                  result.status === 'approved' ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'
                }`}>
                  {result.status}
                </span>
              </div>

              <div className="flex justify-between items-center">
                <span className="text-gray-700 font-medium">AI Confidence:</span>
                <span className="text-gray-800 font-semibold">{result.ai_assessment?.confidence?.toFixed(2) || 'N/A'}</span>
              </div>
            </div>

            <button
              onClick={() => {
                setStep(1);
                setFormData({
                  claim_type: 'health',
                  policy_number: '',
                  incident_date: '',
                  description: '',
                  claim_amount: '',
                });
                setFile(null);
                setClaimId(null);
                setResult(null);
              }}
              className="w-full bg-blue-600 hover:bg-blue-700 text-white py-3 rounded-lg font-semibold"
            >
              Submit Another Claim
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

// Claims List
const ClaimsList = ({ claims, onRefresh }) => {
  const [selectedClaim, setSelectedClaim] = useState(null);

  const getStatusIcon = (status) => {
    if (status === 'approved' || status === 'paid') return <CheckCircle className="w-5 h-5 text-green-600" />;
    if (status === 'rejected') return <AlertCircle className="w-5 h-5 text-red-600" />;
    return <Clock className="w-5 h-5 text-yellow-600" />;
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold text-gray-800">My Claims</h2>
        <button
          onClick={onRefresh}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium"
        >
          Refresh
        </button>
      </div>

      {claims.length === 0 ? (
        <div className="bg-white rounded-xl shadow-sm p-12 text-center border border-gray-200">
          <FileText className="w-16 h-16 text-gray-400 mx-auto mb-4" />
          <p className="text-gray-600 text-lg">No claims found</p>
        </div>
      ) : (
        <div className="grid gap-4">
          {claims.map((claim) => (
            <div
              key={claim.claim_id}
              className="bg-white rounded-xl shadow-sm p-6 border border-gray-200 hover:shadow-md transition-shadow cursor-pointer"
              onClick={() => setSelectedClaim(claim)}
            >
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="text-lg font-bold text-gray-800 mb-1">
                    {claim.claim_type.toUpperCase()} Claim - ${claim.claim_amount}
                  </h3>
                  <p className="text-sm text-gray-600">{claim.claim_id}</p>
                  <p className="text-sm text-gray-600 mt-1">
                    Incident Date: {new Date(claim.incident_date).toLocaleDateString()}
                  </p>
                </div>
                <div className="flex items-center space-x-3">
                  {getStatusIcon(claim.status)}
                  <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                    claim.status === 'approved' ? 'bg-green-100 text-green-800' :
                    claim.status === 'rejected' ? 'bg-red-100 text-red-800' :
                    'bg-yellow-100 text-yellow-800'
                  }`}>
                    {claim.status.replace('_', ' ')}
                  </span>
                </div>
              </div>
              
              {claim.fraud_score !== null && (
                <div className="bg-gray-50 rounded-lg p-3">
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-gray-600">Fraud Risk:</span>
                    <span className={`text-sm font-bold ${
                      claim.fraud_score < 30 ? 'text-green-600' :
                      claim.fraud_score < 60 ? 'text-yellow-600' : 'text-red-600'
                    }`}>
                      {claim.fraud_score}/100
                    </span>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Claim Detail Modal */}
      {selectedClaim && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-6 z-50">
          <div className="bg-white rounded-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto p-8">
            <div className="flex justify-between items-start mb-6">
              <h2 className="text-2xl font-bold text-gray-800">Claim Details</h2>
              <button
                onClick={() => setSelectedClaim(null)}
                className="text-gray-600 hover:text-gray-800 text-2xl"
              >
                ×
              </button>
            </div>

            <div className="space-y-6">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-gray-600">Claim ID</p>
                  <p className="font-medium text-gray-800">{selectedClaim.claim_id}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Type</p>
                  <p className="font-medium text-gray-800">{selectedClaim.claim_type.toUpperCase()}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Amount</p>
                  <p className="font-medium text-gray-800">${selectedClaim.claim_amount}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Status</p>
                  <p className="font-medium text-gray-800">{selectedClaim.status}</p>
                </div>
              </div>

              <div>
                <p className="text-sm text-gray-600 mb-2">Description</p>
                <p className="text-gray-800 bg-gray-50 p-3 rounded-lg">{selectedClaim.description}</p>
              </div>

              {selectedClaim.timeline && selectedClaim.timeline.length > 0 && (
                <div>
                  <p className="text-sm text-gray-600 mb-3 font-medium">Claim Timeline</p>
                  <div className="space-y-3">
                    {selectedClaim.timeline.map((event, index) => (
                      <div key={index} className="flex items-start space-x-3">
                        <div className="w-2 h-2 bg-blue-600 rounded-full mt-2" />
                        <div>
                          <p className="font-medium text-gray-800">{event.status.replace('_', ' ')}</p>
                          <p className="text-sm text-gray-600">{event.note}</p>
                          <p className="text-xs text-gray-500 mt-1">
                            {new Date(event.timestamp).toLocaleString()}
                          </p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

// Main App Component
export default function App() {
  const [currentPage, setCurrentPage] = useState('landing');
  const [user, setUser] = useState(null);

  useEffect(() => {
    // Check if user is logged in
    const token = api.getToken();
    if (token) {
      api.getMe()
        .then((userData) => {
          setUser(userData);
          setCurrentPage('dashboard');
        })
        .catch(() => {
          api.clearToken();
        });
    }
  }, []);

  const handleLogin = (userData) => {
    setUser(userData);
    setCurrentPage('dashboard');
  };

  const handleLogout = () => {
    api.clearToken();
    setUser(null);
    setCurrentPage('landing');
  };

  return (
    <AuthContext.Provider value={{ user, setUser }}>
      {currentPage === 'landing' && (
        <LandingPage onGetStarted={() => setCurrentPage('auth')} />
      )}
      {currentPage === 'auth' && (
        <AuthPage onLogin={handleLogin} />
      )}
      {currentPage === 'dashboard' && user && (
        <Dashboard user={user} onLogout={handleLogout} />
      )}
    </AuthContext.Provider>
  );
}