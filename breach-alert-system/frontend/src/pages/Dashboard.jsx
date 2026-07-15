import React, { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { api } from '../api/client';

const translations = {
  en: {
    title: 'Real-Time Data Breach Alert System',
    subtitle: 'Legal & Government Ecosystem - Monitoring & Protection Dashboard',
    language: 'Language',
    totalMonitors: 'Total Monitors',
    breachesFound: 'Breaches Found',
    avgAlertTime: 'Avg Alert Time',
    resolved: 'Resolved',
    totalMonitorsHint: 'Emails, phones, domains',
    breachesFoundHint: 'Total alerts generated',
    avgAlertTimeHint: 'Target: < 60 seconds',
    resolvedHint: 'Alerts addressed',
    registerTitle: 'Register for Monitoring',
    placeholder: 'Enter email, phone, or domain',
    typeEmail: 'Email',
    typePhone: 'Phone',
    typeDomain: 'Domain',
    registerButton: 'Register',
    activityTitle: 'User Activity Timeline',
    searchPlaceholder: 'Search history',
    allTypes: 'All Types',
    latestMonitors: 'Latest Monitor List',
    recentAlerts: 'Recent Breach Alerts',
    identifier: 'Identifier',
    dataTypes: 'Data Types',
    severity: 'Severity',
    detected: 'Detected',
    action: 'Action',
    recommendedActions: 'Recommended Actions',
    breachTrends: 'Breach Detection Trends (Last 7 Days)',
    footerLine1: 'Real-Time Data Breach Alert System for Legal & Government Ecosystem',
    footerLine2: 'Compliant with DPDP Act 2023 & Section 43A of IT Act',
    footerLine3: 'Last updated:',
    loading: 'Loading dashboard...',
    fetchError: 'Failed to fetch dashboard data',
    registrationFailed: 'Registration failed',
    scanFinished: 'Scan finished:',
    newBreach: 'new breach detected',
    newBreaches: 'new breaches detected',
    scanAllButton: 'Scan All Monitors',
    resolveButton: 'Resolve',
    resolvedText: 'Resolved',
    statusRegistered: 'Registered',
    statusMonitorAdded: 'Monitor Added',
    statusScanComplete: 'Scan Complete',
    statusAlreadyRegistered: 'Already Registered',
    uploadDatasetTitle: 'Upload Dataset for Import',
    uploadDatasetHint: 'Attach CSV, JSON, or plain text with identifiers',
    uploadFileButton: 'Choose File',
    uploadTypeLabel: 'Default Identifier Type',
    uploadButton: 'Upload & Scan',
    uploadSuccess: 'Dataset imported successfully.',
    uploadFailed: 'Dataset upload failed',
    noUploadSelected: 'No dataset file selected',
    noHistory: 'No monitoring history yet.',
    noMatches: 'No matching history entries found.',
    noMonitors: 'No monitored identifiers yet.',
    noAlerts: 'No breach alerts found',
    noActions: 'No active alerts. Your monitored identifiers are secure.',
    systemStatus: 'System Status',
    systemHealthy: 'Normal operation',
    systemAlert: 'Breach alarm active',
    action1: 'Immediately change all passwords on affected accounts',
    action2: 'Enable Two-Factor Authentication (2FA) everywhere possible',
    action3: 'Review account activity for unauthorized access',
    action4: 'Monitor financial statements for suspicious transactions',
    actionCritical1: 'Contact financial institutions to freeze accounts if financial data exposed',
    actionCritical2: 'Report to CERT-In (https://cert-in.org.in)',
  },
  hi: {
    title: 'रियल-टाइम डेटा उल्लंघन अलर्ट सिस्टम',
    subtitle: 'कानूनी और सरकारी इकोसिस्टम - मॉनिटरिंग और सुरक्षा डैशबोर्ड',
    language: 'भाषा',
    totalMonitors: 'कुल मॉनिटर',
    breachesFound: 'पाए गए उल्लंघन',
    avgAlertTime: 'औसत अलर्ट समय',
    resolved: 'हल किया गया',
    totalMonitorsHint: 'ईमेल, फोन, डोमेन',
    breachesFoundHint: 'कुल अलर्ट उत्पन्न',
    avgAlertTimeHint: 'लक्ष्य: < 60 सेकंड',
    resolvedHint: 'हल किए गए अलर्ट',
    registerTitle: 'मॉनिटरिंग के लिए पंजीकरण',
    placeholder: 'ईमेल, फोन या डोमेन दर्ज करें',
    typeEmail: 'ईमेल',
    typePhone: 'फोन',
    typeDomain: 'डोमेन',
    registerButton: 'पंजीकरण',
    activityTitle: 'उपयोगकर्ता गतिविधि टाइमलाइन',
    searchPlaceholder: 'इतिहास खोजें',
    allTypes: 'सभी प्रकार',
    latestMonitors: 'नवीनतम मॉनिटर सूची',
    recentAlerts: 'हाल के उल्लंघन अलर्ट',
    identifier: 'पहचानकर्ता',
    dataTypes: 'डेटा प्रकार',
    severity: 'गंभीरता',
    detected: 'पता चला',
    action: 'कार्रवाई',
    recommendedActions: 'सुझाए गए कदम',
    breachTrends: 'उल्लंघन ट्रेंड (पिछले 7 दिन)',
    footerLine1: 'कानूनी और सरकारी इकोसिस्टम के लिए रियल-टाइम डेटा उल्लंघन अलर्ट सिस्टम',
    footerLine2: 'DPDP एक्ट 2023 और IT एक्ट सेक्शन 43A के अनुरूप',
    footerLine3: 'अंतिम अपडेट:',
    loading: 'डैशबोर्ड लोड हो रहा है...',
    fetchError: 'डैशबोर्ड डेटा प्राप्त करने में विफल',
    registrationFailed: 'पंजीकरण विफल',
    scanFinished: 'स्कैन समाप्त:',
    newBreach: 'नया उल्लंघन पाया गया',
    newBreaches: 'नए उल्लंघन पाए गए',
    scanAllButton: 'सभी मॉनिटर्स स्कैन करें',
    resolveButton: 'हल करें',
    resolvedText: 'हल किया गया',
    statusRegistered: 'पंजीकृत',
    statusMonitorAdded: 'मॉनिटर जोड़ा गया',
    statusScanComplete: 'स्कैन पूरा',
    statusAlreadyRegistered: 'पहले से पंजीकृत',
    uploadDatasetTitle: 'डेटासेट अपलोड करें',
    uploadDatasetHint: 'CSV, JSON या टेक्स्ट फाइल में पहचानकर्ता लगाएं',
    uploadFileButton: 'फाइल चुनें',
    uploadTypeLabel: 'डिफ़ॉल्ट पहचान प्रकार',
    uploadButton: 'अपलोड और स्कैन करें',
    uploadSuccess: 'डेटासेट सफलतापूर्वक आयात किया गया।',
    uploadFailed: 'डेटासेट अपलोड विफल',
    noUploadSelected: 'कोई डेटासेट फाइल चयनित नहीं की गई',
    noHistory: 'अभी तक कोई मॉनिटरिंग इतिहास नहीं है।',
    noMatches: 'कोई मेल खाने वाला इतिहास नहीं मिला।',
    noMonitors: 'अभी तक कोई मॉनिटर नहीं है।',
    noAlerts: 'कोई उल्लंघन अलर्ट नहीं मिला',
    noActions: 'कोई सक्रिय अलर्ट नहीं है। आपके मॉनिटर किए गए पहचानकर्ता सुरक्षित हैं।',
    systemStatus: 'सिस्टम स्थिति',
    systemHealthy: 'सामान्य संचालन',
    systemAlert: 'उल्लंघन अलर्ट सक्रिय',
    action1: 'प्रभावित खातों के सभी पासवर्ड तुरंत बदलें',
    action2: 'कहाँ भी संभव हो दो-चरणीय सत्यापन (2FA) सक्षम करें',
    action3: 'अनधिकृत उपयोग के लिए खाता गतिविधि की समीक्षा करें',
    action4: 'संदिग्ध लेनदेन के लिए वित्तीय कथनों की निगरानी करें',
    actionCritical1: 'यदि वित्तीय डेटा उजागर हुआ हो तो वित्तीय संस्थानों से संपर्क करें और खातों को फ्रीज करें',
    actionCritical2: 'CERT-In को रिपोर्ट करें (https://cert-in.org.in)',
  },
  gu: {
    title: 'રિયલ-ટાઇમ ડેટા બ્રેચ અલર્ટ સિસ્ટમ',
    subtitle: 'કાનૂની અને સરકારી ઇકોસિસ્ટમ - મોનિટરિંગ અને સુરક્ષા પેનલ',
    language: 'ભાષા',
    totalMonitors: 'કુલ監測者',
    breachesFound: 'કુલ બ્રેચો',
    avgAlertTime: 'સરેરાશ અલર્ટ સમય',
    resolved: 'સફ્ળતા',
    totalMonitorsHint: 'ઇમેલ, ફોન, ડોમેન',
    breachesFoundHint: 'કુલ અલર્ટ્સ',
    avgAlertTimeHint: 'ટાર્ગેટ: < 60 સેકન્ડ',
    resolvedHint: 'સલામતી પામેલ અલર્ટ્સ',
    registerTitle: 'મોનિટરિંગ માટે રજીસ્ટર કરો',
    placeholder: 'ઇમેલ, ફોન અથવા ડોમેન દાખલ કરો',
    typeEmail: 'ઇમેલ',
    typePhone: 'ફોન',
    typeDomain: 'ડોમેન',
    registerButton: 'રજીસ્ટર',
    activityTitle: 'વપરાશકર્તા પ્રવૃત્તિ ટાઇમલાઇન',
    searchPlaceholder: 'ઇતિહાસ શોધો',
    allTypes: 'બધા પ્રકાર',
    latestMonitors: 'નવીનતમ監測者 સૂચી',
    recentAlerts: 'હાલના બ્રેચ અલર્ટ્સ',
    identifier: 'ઓળખ',
    dataTypes: 'ડેટા પ્રકારો',
    severity: 'જટિલતા',
    detected: 'મળ્યા',
    action: 'ક્રિયા',
    recommendedActions: 'સુચવેલ ક્રિયાઓ',
    breachTrends: 'બ્રેચ શોધનો એકંદર ટ્રેન્ડ (છેલ્લા 7 દિવસ)',
    footerLine1: 'કાનૂની અને સરકારી ઇકોસિસ્ટમ માટે રિયલ-ટાઇમ ડેટા બ્રેચ અલર્ટ સિસ્ટમ',
    footerLine2: 'DPDP એક્ટ 2023 અને IT એક્ટ સેકશન 43A સાથે સુસંગત',
    footerLine3: 'છેલ્લું અપડેટ:',
    loading: 'ડેશબોર્ડ લોડ થાય છે...',
    fetchError: 'ડેશબોર્ડ ડેટા લાવવામાં નિષ્ફળતા',
    registrationFailed: 'રજીસ્ટ્રેશન નિષ્ફળ',
    scanFinished: 'સ્કેન સંપૂર્ણ:',
    newBreach: 'નવા બ્રેચ શોધાયા',
    newBreaches: 'નવા બ્રેચો શોધાયા',
    resolveButton: 'સફળ કરો',
    resolvedText: 'સફળ',
    statusRegistered: 'રજીસ્ટર થયું',
    statusMonitorAdded: 'મોનિટર ઉમેર્યું',
    statusScanComplete: 'સ્કેન પૂર્ણ',
    statusAlreadyRegistered: 'પહેલેથી રજીસ્ટર થયું',
    uploadDatasetTitle: 'ડેટાસેટ અપલોડ કરો',
    uploadDatasetHint: 'CSV, JSON અથવા સાદો ટેક્સ્ટ ફાઇલ સાથે ઓળખકર્તાઓ જોડો',
    uploadFileButton: 'ફાઇલ પસંદ કરો',
    uploadTypeLabel: 'ડિફૉલ્ટ ઓળખ પ્રકાર',
    uploadButton: 'અપલોડ અને સ્કેન કરો',
    uploadSuccess: 'ડેટાસેટ સફળતાપૂર્વક આયાત થયું.',
    uploadFailed: 'ડેટાસેટ અપલોડ નિષ્ફળ',
    noUploadSelected: 'કોઈ ડેટાસેટ ફાઇલ પસંદ કરવામાં આવી નથી',
    noHistory: 'હજી સુધી કોઈ મોનિટરિંગ ઇતિહાસ નથી.',
    noMatches: 'કોઈ મેળ ખાતો ઇતિહાસ મળ્યો નથી.',
    noMonitors: 'હજી સુધી કોઈ監測者 નથી.',
    noAlerts: 'કોઈ બ્રેચ અલર્ટ મળ્યો નથી',
    noActions: 'કોઈ સક્રિય અલર્ટ નથી. તમારા監測ેડ ઓળખકર્તાઓ સુરક્ષિત છે.',
    action1: 'પ્રભાવિત खातાઓના બધા પાસવર્ડને તુરંત બદલો',
    action2: 'જ્યાં શક્ય હોય ત્યાં બે-ફેક્ટર ઓથેન્ટિકેશન (2FA) સક્ષમ કરો',
    action3: 'અનાધિકૃત પ્રવૃત્તિ માટે એકાઉન્ટ પ્રવૃત્તિની સમીક્ષા કરો',
    action4: 'સંદિગ્ધ વ્યવહાર માટે નાણાકીય નિવેદનોની દેખરેખ રાખો',
    actionCritical1: 'જો નાણાકીય ડેટા ઉજ exposed હોય તો નાણાકીય સંસ્થાઓનો સંપર્ક કરો અને એકાઉન્ટ્સ ફ્રોઝ કરો',
    actionCritical2: 'CERT-In ને રિપોર્ટ કરો (https://cert-in.org.in)',
  },
};

const Dashboard = ({ user, onLogout }) => {
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [identifier, setIdentifier] = useState('');
  const [identifierType, setIdentifierType] = useState('email');
  const [registerStatus, setRegisterStatus] = useState(null);
  const [datasetFile, setDatasetFile] = useState(null);
  const [datasetType, setDatasetType] = useState('email');
  const [uploadStatus, setUploadStatus] = useState(null);
  const [uploadMessage, setUploadMessage] = useState(null);
  const [historyEntries, setHistoryEntries] = useState([]);
  const [historySearch, setHistorySearch] = useState('');
  const [historyFilter, setHistoryFilter] = useState('all');
  const [language, setLanguage] = useState('en');
  const [showProfile, setShowProfile] = useState(false);
  const [loginActivity, setLoginActivity] = useState([]);
  const [scanStatus, setScanStatus] = useState(null);
  const t = translations[language];

  useEffect(() => {
    fetchDashboardData();
    const storedActivity = JSON.parse(localStorage.getItem('breach_alert_activity_log') || '[]');
    setLoginActivity(storedActivity);
    const interval = setInterval(fetchDashboardData, 30000); // Poll every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchDashboardData = async () => {
    try {
      const data = await api.getDashboard();
      setDashboardData(data);
      setLoading(false);
      setError(null);
    } catch (err) {
      setError('Failed to fetch dashboard data');
      setLoading(false);
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    try {
      const result = await api.register(identifier, identifierType);
      const entry = {
        id: `${Date.now()}-${identifier}`,
        identifier,
        type: identifierType,
        status: result.status || 'registered',
        message: result.message,
        timestamp: new Date().toISOString(),
      };

      setHistoryEntries((prev) => [entry, ...prev]);
      setRegisterStatus({ success: true, message: result.message });
      setIdentifier('');

      try {
        const scanResult = await api.scanAll();
        const scanMessage = language === 'en'
          ? `${t.scanFinished} ${scanResult.new_breaches} ${scanResult.new_breaches === 1 ? t.newBreach : t.newBreaches}`
          : language === 'hi'
            ? `${t.scanFinished} ${scanResult.new_breaches} ${scanResult.new_breaches === 1 ? 'नया उल्लंघन पाया गया' : 'नए उल्लंघन पाए गए'}`
            : `${t.scanFinished} ${scanResult.new_breaches} ${scanResult.new_breaches === 1 ? 'નવા બ્રેચ શોધાયા' : 'નવા બ્રેચો શોધાયા'}`;

        setHistoryEntries((prev) => [
          {
            id: `${Date.now()}-scan`,
            identifier,
            type: identifierType,
            status: 'scan_complete',
            message: scanMessage,
            timestamp: new Date().toISOString(),
          },
          ...prev,
        ]);
        setScanStatus({ success: true, message: scanMessage });
      } catch (scanError) {
        console.error('Scan failed:', scanError);
        setScanStatus({ success: false, message: scanError.message || 'Scan failed' });
      }

      fetchDashboardData();
    } catch (err) {
      setRegisterStatus({ success: false, message: err.message || t.registrationFailed });
    }
  };

  const handleResolveAlert = async (alertId) => {
    try {
      await api.resolveAlert(alertId);
      fetchDashboardData();
    } catch (err) {
      console.error('Failed to resolve alert:', err);
    }
  };

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'Critical': return 'bg-red-600 text-white';
      case 'High': return 'bg-orange-500 text-white';
      case 'Medium': return 'bg-yellow-500 text-black';
      case 'Low': return 'bg-green-500 text-white';
      default: return 'bg-gray-500 text-white';
    }
  };

  const getHistoryStatusStyle = (status) => {
    switch (status) {
      case 'registered':
      case 'monitor_created':
        return 'bg-blue-600 text-white';
      case 'scan_complete':
        return 'bg-green-600 text-white';
      case 'already_registered':
        return 'bg-yellow-500 text-black';
      default:
        return 'bg-gray-600 text-white';
    }
  };

  const getHistoryStatusLabel = (status) => {
    switch (status) {
      case 'registered': return t.statusRegistered;
      case 'monitor_created': return t.statusMonitorAdded;
      case 'scan_complete': return t.statusScanComplete;
      case 'already_registered': return t.statusAlreadyRegistered;
      default: return status?.replace('_', ' ').replace(/\b\w/g, c => c.toUpperCase());
    }
  };

  const getActivityEntries = () => {
    const backendEntries = (dashboardData?.monitored_identifiers || []).map((monitor) => ({
      id: `monitor-${monitor.id}`,
      identifier: monitor.identifier,
      type: monitor.type,
      status: 'monitor_created',
      message: `${monitor.type.toUpperCase()} ${language === 'en' ? 'monitoring record saved' : language === 'hi' ? 'मॉनिटरिंग रिकॉर्ड सेव किया गया' : 'મોનિટરિંગ રેકોર્ડ સેવ કરવામાં આવ્યો'}`,
      timestamp: monitor.created_at,
    }));

    const combinedEntries = [...historyEntries, ...backendEntries];
    return combinedEntries
      .sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
      .slice(0, 12);
  };

  const getFilteredActivityEntries = () => {
    const query = historySearch.trim().toLowerCase();

    return getActivityEntries().filter((entry) => {
      const matchesFilter = historyFilter === 'all' || entry.type === historyFilter;
      const matchesSearch = !query ||
        (entry.identifier || '').toLowerCase().includes(query) ||
        (entry.message || '').toLowerCase().includes(query) ||
        (entry.type || '').toLowerCase().includes(query);

      return matchesFilter && matchesSearch;
    });
  };

  const hasActiveBreach = (dashboardData?.recent_alerts || []).some((alert) => !alert.resolved);

  const getRecommendedActions = () => {
    if (!dashboardData || !dashboardData.recent_alerts) return [];
    
    const activeAlerts = dashboardData.recent_alerts.filter(alert => !alert.resolved);
    if (activeAlerts.length === 0) return [];
    
    const highestSeverity = activeAlerts.reduce((max, alert) => {
      const severityOrder = { Critical: 4, High: 3, Medium: 2, Low: 1 };
      return severityOrder[alert.severity] > severityOrder[max.severity] ? alert : max;
    }, activeAlerts[0]);

    const baseActions = [
      t.action1,
      t.action2,
      t.action3,
      t.action4,
    ];

    if (highestSeverity.severity === 'Critical') {
      return [t.actionCritical1, ...baseActions.slice(0, 3)];
    }

    return baseActions.slice(0, 4);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center">
        <div className="text-white text-xl">{t.loading}</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center">
        <div className="text-red-500 text-xl">{t.fetchError}</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-900 text-white p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8 flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          <div>
            <h1 className="text-4xl font-bold text-blue-400 mb-2">
              {t.title}
            </h1>
            <p className="text-gray-400">
              {t.subtitle}
            </p>
            {user?.name && (
              <div className="mt-2 text-sm text-gray-300">
                Signed in as <span className="text-blue-300 font-semibold">{user.name}</span>
              </div>
            )}
          </div>
          <div className="flex flex-col sm:flex-row items-start sm:items-center gap-3">
            <div className={`flex items-center gap-3 rounded-lg border px-4 py-3 ${hasActiveBreach ? 'bg-red-900/40 border-red-500' : 'bg-green-900/40 border-green-500'}`}>
              <span className={`h-3 w-3 rounded-full ${hasActiveBreach ? 'bg-red-500' : 'bg-green-500'} shadow-[0_0_10px_currentColor]`}></span>
              <div>
                <div className="text-xs uppercase tracking-wide text-gray-200">{t.systemStatus}</div>
                <div className="text-sm font-semibold text-white">
                  {hasActiveBreach ? t.systemAlert : t.systemHealthy}
                </div>
              </div>
            </div>
            <div className="flex items-center gap-3 bg-gray-800 rounded-lg border border-gray-700 px-4 py-3">
              <label className="text-sm text-gray-300">{t.language}</label>
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className="bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-blue-500"
              >
                <option value="en">English</option>
                <option value="hi">हिन्दी</option>
                <option value="gu">ગુજરાતી</option>
              </select>
            </div>
            <button
              type="button"
              onClick={() => setShowProfile((prev) => !prev)}
              className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg text-sm font-semibold"
            >
              Profile
            </button>
            <button
              type="button"
              onClick={onLogout}
              className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg text-sm font-semibold"
            >
              Logout
            </button>
          </div>
        </div>

        {showProfile && user && (
          <div className="mb-8 bg-gray-800 rounded-lg p-6 border border-gray-700">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div>
                <h2 className="text-xl font-semibold text-blue-300 mb-2">User Profile</h2>
                <div className="text-gray-300">Name: <span className="font-semibold text-white">{user.name}</span></div>
                <div className="text-gray-300">Email: <span className="font-semibold text-white">{user.email}</span></div>
                <div className="mt-3 bg-gray-900 rounded-lg px-4 py-3 border border-gray-700 text-sm text-gray-400">
                  Logged in session is active and saved in this browser.
                </div>
              </div>

              <div>
                <h3 className="text-lg font-semibold text-blue-300 mb-3">Recent Login Activity</h3>
                <div className="space-y-3 max-h-[260px] overflow-y-auto pr-1">
                  {loginActivity.length > 0 ? (
                    loginActivity.map((activity) => (
                      <div key={activity.id} className="bg-gray-900 rounded-lg p-3 border border-gray-700">
                        <div className="flex items-center justify-between gap-3">
                          <div>
                            <div className="font-semibold text-sm text-white">{activity.name}</div>
                            <div className="text-xs text-gray-400">{activity.email}</div>
                          </div>
                          <div className="text-xs text-blue-300 uppercase">{activity.action}</div>
                        </div>
                        <div className="mt-2 text-xs text-gray-500">{new Date(activity.timestamp).toLocaleString()}</div>
                      </div>
                    ))
                  ) : (
                    <div className="text-gray-500 text-sm">No login activity recorded yet.</div>
                  )}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* KPI Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <div className="text-gray-400 text-sm mb-2">{t.totalMonitors}</div>
            <div className="text-3xl font-bold text-blue-400">
              {dashboardData?.total_monitors || 0}
            </div>
            <div className="text-gray-500 text-xs mt-2">{t.totalMonitorsHint}</div>
          </div>

          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <div className="text-gray-400 text-sm mb-2">{t.breachesFound}</div>
            <div className="text-3xl font-bold text-red-400">
              {dashboardData?.breaches_found || 0}
            </div>
            <div className="text-gray-500 text-xs mt-2">{t.breachesFoundHint}</div>
          </div>

          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <div className="text-gray-400 text-sm mb-2">{t.avgAlertTime}</div>
            <div className="text-3xl font-bold text-green-400">
              {dashboardData?.avg_alert_time_seconds || 0}s
            </div>
            <div className="text-gray-500 text-xs mt-2">{t.avgAlertTimeHint}</div>
          </div>

          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <div className="text-gray-400 text-sm mb-2">{t.resolved}</div>
            <div className="text-3xl font-bold text-yellow-400">
              {dashboardData?.resolved_pct || 0}%
            </div>
            <div className="text-gray-500 text-xs mt-2">{t.resolvedHint}</div>
          </div>
        </div>

        {/* Register Form */}
        <div className="bg-gray-800 rounded-lg p-6 border border-gray-700 mb-8">
          <h2 className="text-xl font-semibold mb-4 text-blue-300">{t.registerTitle}</h2>
          <form onSubmit={handleRegister} className="flex flex-col md:flex-row gap-4">
            <input
              type="text"
              value={identifier}
              onChange={(e) => setIdentifier(e.target.value)}
              placeholder={t.placeholder}
              className="flex-1 bg-gray-700 border border-gray-600 rounded-lg px-4 py-2 text-white placeholder-gray-400 focus:outline-none focus:border-blue-500"
              required
            />
            <select
              value={identifierType}
              onChange={(e) => setIdentifierType(e.target.value)}
              className="bg-gray-700 border border-gray-600 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-blue-500"
            >
              <option value="email">{t.typeEmail}</option>
              <option value="phone">{t.typePhone}</option>
              <option value="domain">{t.typeDomain}</option>
            </select>
            <button
              type="submit"
              className="bg-blue-600 hover:bg-blue-700 text-white font-semibold px-6 py-2 rounded-lg transition-colors"
            >
              {t.registerButton}
            </button>
            <button
              type="button"
              onClick={async () => {
                try {
                  const scanResult = await api.scanAll();
                  const scanMessage = language === 'en'
                    ? `${t.scanFinished} ${scanResult.new_breaches} ${scanResult.new_breaches === 1 ? t.newBreach : t.newBreaches}`
                    : language === 'hi'
                      ? `${t.scanFinished} ${scanResult.new_breaches} ${scanResult.new_breaches === 1 ? 'नया उल्लंघन पाया गया' : 'नए उल्लंघन पाए गए'}`
                      : `${t.scanFinished} ${scanResult.new_breaches} ${scanResult.new_breaches === 1 ? 'નવા બ્રેચ શોધાયા' : 'નવા બ્રેચો શોધાયા'}`;
                  setScanStatus({ success: true, message: scanMessage });
                  setHistoryEntries((prev) => [
                    {
                      id: `${Date.now()}-scan`,
                      identifier: 'All monitors',
                      type: 'all',
                      status: 'scan_complete',
                      message: scanMessage,
                      timestamp: new Date().toISOString(),
                    },
                    ...prev,
                  ]);
                  fetchDashboardData();
                } catch (scanError) {
                  setScanStatus({ success: false, message: scanError.message || 'Scan failed' });
                }
              }}
              className="bg-green-600 hover:bg-green-700 text-white font-semibold px-6 py-2 rounded-lg transition-colors"
            >
              {t.scanAllButton}
            </button>
          </form>
          <div className="mt-6 p-4 bg-gray-900 rounded-lg border border-gray-700">
            <h3 className="text-lg font-semibold text-blue-300 mb-2">{t.uploadDatasetTitle}</h3>
            <div className="text-gray-400 text-sm mb-4">{t.uploadDatasetHint}</div>
            <div className="flex flex-col md:flex-row gap-3 items-center">
              <div className="flex-1">
                <label className="block text-sm text-gray-200 mb-1" htmlFor="dataset-file">
                  {t.uploadFileButton}
                </label>
                <input
                  id="dataset-file"
                  type="file"
                  accept=".csv,.json,.txt"
                  onChange={(e) => setDatasetFile(e.target.files?.[0] || null)}
                  className="w-full text-sm text-white bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 file:bg-blue-600 file:text-white file:px-3 file:py-1"
                />
              </div>
              <div className="flex-1">
                <label className="block text-sm text-gray-200 mb-1" htmlFor="dataset-type">
                  {t.uploadTypeLabel}
                </label>
                <select
                  id="dataset-type"
                  value={datasetType}
                  onChange={(e) => setDatasetType(e.target.value)}
                  className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-blue-500"
                >
                  <option value="email">{t.typeEmail}</option>
                  <option value="phone">{t.typePhone}</option>
                  <option value="domain">{t.typeDomain}</option>
                </select>
              </div>
              <button
                type="button"
                onClick={async () => {
                  if (!datasetFile) {
                    setUploadStatus(false);
                    setUploadMessage(t.uploadFailed + ': ' + t.noUploadSelected);
                    return;
                  }
                  try {
                    const result = await api.uploadDataset(datasetFile, datasetType);
                    setUploadStatus(true);
                    setUploadMessage(result.message || t.uploadSuccess);
                    setUploadStatus(true);
                    setHistoryEntries((prev) => [
                      {
                        id: `${Date.now()}-upload`,
                        identifier: datasetFile.name,
                        type: 'dataset',
                        status: 'upload_complete',
                        message: result.message || t.uploadSuccess,
                        timestamp: new Date().toISOString(),
                      },
                      ...prev,
                    ]);
                    setDatasetFile(null);
                    fetchDashboardData();
                  } catch (uploadError) {
                    setUploadStatus(false);
                    setUploadMessage(uploadError.message || t.uploadFailed);
                  }
                }}
                className="bg-indigo-600 hover:bg-indigo-700 text-white font-semibold px-6 py-2 rounded-lg transition-colors"
              >
                {t.uploadButton}
              </button>
            </div>
            {uploadMessage && (
              <div className={`mt-4 p-3 rounded-lg ${uploadStatus ? 'bg-green-900 text-green-300' : 'bg-red-900 text-red-300'}`}>
                {uploadMessage}
              </div>
            )}
          </div>
          {registerStatus && (
            <div className={`mt-4 p-3 rounded-lg ${registerStatus.success ? 'bg-green-900 text-green-300' : 'bg-red-900 text-red-300'}`}>
              {registerStatus.message}
            </div>
          )}
          {scanStatus && (
            <div className={`mt-4 p-3 rounded-lg ${scanStatus.success ? 'bg-green-900 text-green-300' : 'bg-red-900 text-red-300'}`}>
              {scanStatus.message}
            </div>
          )}
        </div>

        {/* Monitoring History */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-3 mb-4">
              <h2 className="text-xl font-semibold text-blue-300">{t.activityTitle}</h2>
              <div className="flex flex-col md:flex-row gap-2">
                <input
                  type="text"
                  value={historySearch}
                  onChange={(e) => setHistorySearch(e.target.value)}
                  placeholder={t.searchPlaceholder}
                  className="bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-400 focus:outline-none focus:border-blue-500"
                />
                <select
                  value={historyFilter}
                  onChange={(e) => setHistoryFilter(e.target.value)}
                  className="bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-blue-500"
                >
                  <option value="all">{t.allTypes}</option>
                  <option value="email">{t.typeEmail}</option>
                  <option value="phone">{t.typePhone}</option>
                  <option value="domain">{t.typeDomain}</option>
                </select>
              </div>
            </div>
            <div className="space-y-3 max-h-[340px] overflow-y-auto pr-1">
              {getFilteredActivityEntries().length > 0 ? (
                getFilteredActivityEntries().map((entry) => (
                  <div key={entry.id} className="bg-gray-900 rounded-lg p-3 border border-gray-700">
                    <div className="flex items-center justify-between gap-3 mb-2">
                      <div>
                        <div className="font-semibold text-sm text-white">{entry.identifier}</div>
                        <div className="text-xs text-gray-400">{entry.type?.toUpperCase() || 'DATA'} record</div>
                      </div>
                      <span className={`px-2 py-1 rounded-full text-[11px] font-semibold ${getHistoryStatusStyle(entry.status)}`}>
                        {getHistoryStatusLabel(entry.status)}
                      </span>
                    </div>
                    <div className="text-sm text-gray-300">{entry.message}</div>
                    <div className="mt-2 text-xs text-gray-500">{new Date(entry.timestamp).toLocaleString()}</div>
                  </div>
                ))
              ) : (
                <div className="text-gray-500 text-sm">{t.noMatches}</div>
              )}
            </div>
          </div>

          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <h2 className="text-xl font-semibold mb-4 text-blue-300">{t.latestMonitors}</h2>
            <div className="space-y-3 max-h-[340px] overflow-y-auto pr-1">
              {dashboardData?.monitored_identifiers?.length > 0 ? (
                dashboardData.monitored_identifiers.map((monitor) => (
                  <div key={monitor.id} className="bg-gray-900 rounded-lg p-3 border border-gray-700">
                    <div className="flex items-center justify-between gap-3">
                      <div>
                        <div className="font-semibold text-sm text-white">{monitor.identifier}</div>
                        <div className="text-xs text-gray-400">{monitor.type.toUpperCase()} monitor</div>
                      </div>
                      <div className="text-xs text-gray-500">{new Date(monitor.created_at).toLocaleString()}</div>
                    </div>
                  </div>
                ))
              ) : (
                <div className="text-gray-500 text-sm">{t.noMonitors}</div>
              )}
            </div>
          </div>
        </div>

        {/* Main Content Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
          {/* Breach Alerts Table */}
          <div className="lg:col-span-2 bg-gray-800 rounded-lg p-6 border border-gray-700">
            <h2 className="text-xl font-semibold mb-4 text-blue-300">{t.recentAlerts}</h2>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="text-left text-gray-400 border-b border-gray-700">
                    <th className="pb-3 pr-4">{t.identifier}</th>
                    <th className="pb-3 pr-4">{t.dataTypes}</th>
                    <th className="pb-3 pr-4">{t.severity}</th>
                    <th className="pb-3 pr-4">{t.detected}</th>
                    <th className="pb-3">{t.action}</th>
                  </tr>
                </thead>
                <tbody>
                  {dashboardData?.recent_alerts?.length > 0 ? (
                    dashboardData.recent_alerts.map((alert) => (
                      <tr key={alert.id} className="border-b border-gray-700">
                        <td className="py-3 pr-4 font-mono text-sm text-gray-300">
                          {alert.identifier}
                        </td>
                        <td className="py-3 pr-4 text-sm">
                          <div className="font-semibold text-gray-100">{alert.breach_name}</div>
                          <div className="text-xs text-gray-400">Source: {alert.source_type || 'N/A'}</div>
                        </td>
                        <td className="py-3 pr-4 text-sm">
                          {alert.data_classes?.slice(0, 3).join(', ')}
                          {alert.data_classes?.length > 3 && '...'}
                          {alert.num_records_exposed ? (
                            <div className="text-xs text-gray-500 mt-1">Records: {alert.num_records_exposed.toLocaleString()}</div>
                          ) : null}
                        </td>
                        <td className="py-3 pr-4">
                          <span className={`px-2 py-1 rounded text-xs font-semibold ${getSeverityColor(alert.severity)}`}>
                            {alert.severity}
                          </span>
                        </td>
                        <td className="py-3 pr-4 text-sm text-gray-400">
                          {alert.detected_at ? new Date(alert.detected_at).toLocaleString() : 'N/A'}
                        </td>
                        <td className="py-3">
                          {!alert.resolved && (
                            <button
                              onClick={() => handleResolveAlert(alert.id)}
                              className="bg-green-600 hover:bg-green-700 text-white text-xs px-3 py-1 rounded transition-colors"
                            >
                              {t.resolveButton}
                            </button>
                          )}
                          {alert.resolved && (
                            <span className="text-green-400 text-xs">{t.resolvedText}</span>
                          )}
                        </td>
                      </tr>
                    ))
                  ) : (
                    <tr>
                      <td colSpan="5" className="py-8 text-center text-gray-500">
                        {t.noAlerts}
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>

          {/* Recommended Actions */}
          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <h2 className="text-xl font-semibold mb-4 text-blue-300">{t.recommendedActions}</h2>
            {getRecommendedActions().length > 0 ? (
              <div className="space-y-4">
                {getRecommendedActions().map((action, index) => (
                  <div key={index} className="flex items-start gap-3">
                    <div className="bg-blue-600 text-white rounded-full w-6 h-6 flex items-center justify-center text-sm font-bold flex-shrink-0">
                      {index + 1}
                    </div>
                    <p className="text-gray-300 text-sm">{action}</p>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-gray-500 text-sm">
                {t.noActions}
              </div>
            )}
          </div>
        </div>

        {/* Breach Trends Chart */}
        <div className="bg-gray-800 rounded-lg p-6 border border-gray-700 mb-8">
          <h2 className="text-xl font-semibold mb-4 text-blue-300">{t.breachTrends}</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={dashboardData?.daily_counts || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis 
                  dataKey="date" 
                  stroke="#9CA3AF"
                  tick={{ fill: '#9CA3AF' }}
                />
                <YAxis 
                  stroke="#9CA3AF"
                  tick={{ fill: '#9CA3AF' }}
                />
                <Tooltip 
                  contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151' }}
                  itemStyle={{ color: '#fff' }}
                />
                <Bar dataKey="count" fill="#3B82F6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Footer */}
        <div className="text-center text-gray-500 text-sm">
          <p>{t.footerLine1}</p>
          <p className="mt-1">{t.footerLine2}</p>
          <p className="mt-1">{t.footerLine3} {new Date().toLocaleString()}</p>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
