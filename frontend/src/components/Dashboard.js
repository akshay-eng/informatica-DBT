import { useState, useEffect } from 'react';
import { FiMoon, FiSun, FiUpload, FiFile, FiCode, FiDownload, FiAlertCircle } from 'react-icons/fi';
import Editor from '@monaco-editor/react';
import { Link } from 'react-router-dom';
import { FiInfo } from 'react-icons/fi';

import FileUpload from './FileUpload';
import HorizontalWorkflow from './HorizontalWorkflow';
import { convertXMLFile, downloadResults, listModels, readModelFile } from '../services/api';

const Dashboard = ({ darkMode, setDarkMode }) => {
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const [selectedFile, setSelectedFile] = useState(null);
  const [dbtModels, setDbtModels] = useState([]);
  const [selectedModel, setSelectedModel] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [jobId, setJobId] = useState(null);
  const [error, setError] = useState(null);
  const [conversionSettings, setConversionSettings] = useState({
    flavor: 'powercenter',
    skip_llm: false,
    llm_provider: 'openai',
    target_platform: 'snowflake'
  });
  const [workflowStage, setWorkflowStage] = useState(-1);
  const [workflowStages, setWorkflowStages] = useState([]);
  const [accuracyScore, setAccuracyScore] = useState(null);
  const [reportContent, setReportContent] = useState(null);
  const [activeTab, setActiveTab] = useState('models'); // 'models', 'accuracy', 'report'
  const [xmlLineCount, setXmlLineCount] = useState(0);

  const handleFileUpload = async (files) => {
    const newFiles = await Promise.all(Array.from(files).map(async (file) => {
      // Count lines in XML file
      if (file.name.endsWith('.xml') || file.name.endsWith('.xmt')) {
        try {
          const text = await file.text();
          const lines = text.split('\n').length;
          setXmlLineCount(lines);
        } catch (err) {
          console.error('Error counting lines:', err);
        }
      }

      return {
        name: file.name,
        size: file.size,
        file: file,
        id: Date.now() + Math.random()
      };
    }));
    setUploadedFiles([...uploadedFiles, ...newFiles]);
  };

  const handleProcessFiles = async (e) => {
    // Prevent any form submission or default behavior
    if (e) {
      e.preventDefault();
      e.stopPropagation();
    }

    if (uploadedFiles.length === 0) return;

    setIsProcessing(true);
    setError(null);
    setDbtModels([]); // Clear previous models
    setSelectedModel(null); // Clear selected model
    setWorkflowStage(0);

    // Initialize workflow stages - simplified
    const stages = conversionSettings.skip_llm
      ? [
          { name: 'Uploading File', description: 'Sending XML file to backend...', output: null, duration: null },
          { name: 'Parsing XML', description: 'Extracting metadata and structure...', output: null, duration: null },
          { name: 'Building Graph', description: 'Creating transformation graph...', output: null, duration: null },
        ]
      : [
          { name: 'Uploading File', description: 'Sending XML file to backend...', output: null, duration: null },
          { name: 'Parsing XML', description: 'Extracting metadata and structure...', output: null, duration: null },
          { name: 'Building Graph', description: 'Creating transformation graph...', output: null, duration: null },
          { name: 'Generating DBT Models', description: 'Using LLM to create SQL models...', output: null, duration: null },
        ];

    setWorkflowStages(stages);

    try {
      // Process each file
      for (const fileData of uploadedFiles) {
        try {
          // Stage 0: Uploading - simulate upload (2 seconds)
          setWorkflowStage(0);
          setWorkflowStages([...stages]);
          await new Promise(resolve => setTimeout(resolve, 2000));
          stages[0].output = 'File uploaded successfully';
          stages[0].duration = '2.0s';
          setWorkflowStages([...stages]);

          // Stage 1: Parsing XML - simulate parsing (10 seconds)
          setWorkflowStage(1);
          setWorkflowStages([...stages]);
          await new Promise(resolve => setTimeout(resolve, 10000));
          stages[1].output = 'Metadata extracted';
          stages[1].duration = '10.0s';
          setWorkflowStages([...stages]);

          // Stage 2: Building Graph - simulate graph building (8 seconds)
          setWorkflowStage(2);
          setWorkflowStages([...stages]);
          await new Promise(resolve => setTimeout(resolve, 8000));
          stages[2].output = 'Transformation graph created';
          stages[2].duration = '8.0s';
          setWorkflowStages([...stages]);

          // Now make the actual API call (this is where the real work happens)
          if (!conversionSettings.skip_llm) {
            // Stage 3: Generating DBT Models - this waits for actual LLM response
            setWorkflowStage(3);
            setWorkflowStages([...stages]);
          }

          const llmStart = Date.now();
          const response = await convertXMLFile(fileData.file, conversionSettings);
          const llmDuration = ((Date.now() - llmStart) / 1000).toFixed(1);

          // Store the job ID for later use
          setJobId(response.job_id);

          // Store accuracy score and report path
          if (response.accuracy_score) {
            setAccuracyScore(response.accuracy_score);
            // Auto-switch to accuracy tab after conversion
            setTimeout(() => setActiveTab('accuracy'), 1000);
          }

          // Load report content if available
          if (response.report_path) {
            try {
              // Extract relative path from full path
              const reportRelPath = response.report_path.split('/output/')[1];
              if (reportRelPath) {
                const reportResponse = await readModelFile(response.job_id, reportRelPath);
                setReportContent(reportResponse.content);
              }
            } catch (reportError) {
              console.error('Error loading report:', reportError);
            }
          }

          // Update the final stage
          if (!conversionSettings.skip_llm) {
            stages[3].output = `${response.models_generated || 0} SQL models generated`;
            stages[3].duration = `${llmDuration}s`;
            setWorkflowStages([...stages]);
          }

          // Fetch and display the models
          try {
            const modelsResponse = await listModels(response.job_id);
            const modelsList = modelsResponse.models || [];

            if (modelsList.length > 0) {
              const newModels = modelsList.map((model) => ({
                id: `${response.job_id}_${model.name}`,
                name: model.name,
                path: model.path,
                content: null, // Will be loaded when selected
                fileName: fileData.name,
                jobId: response.job_id,
                size: model.size,
                metadataPath: response.metadata_path,
                graphPath: response.graph_path,
                reportPath: response.report_path
              }));

              setDbtModels(prev => [...prev, ...newModels]);

              // Auto-select the first model
              if (newModels.length > 0) {
                loadModelContent(newModels[0]);
              }
            } else if (response.models_generated === 0 && !conversionSettings.skip_llm) {
              setError('No models were generated. This may be due to the input file structure or LLM configuration. Metadata and graph files were created successfully.');
            }
          } catch (listError) {
            console.error('Error listing models:', listError);
            if (response.models_generated > 0) {
              setError('Conversion succeeded but failed to list models. Try downloading the results.');
            }
          }

          // Mark all stages as complete
          setWorkflowStage(stages.length);

        } catch (fileError) {
          console.error(`Error processing ${fileData.name}:`, fileError);
          setError(`Failed to process ${fileData.name}: ${fileError.response?.data?.detail || fileError.message}`);
          setWorkflowStage(-1);
        }
      }

    } catch (err) {
      console.error('Conversion error:', err);
      setError(err.response?.data?.detail || err.message || 'Failed to convert files');
      setWorkflowStage(-1);
    } finally {
      setIsProcessing(false);
    }
  };

  // Load model content when selected
  const loadModelContent = async (model) => {
    if (!model || !model.jobId || !model.path) return;

    // If already loaded, just select it
    if (model.content) {
      setSelectedModel(model);
      return;
    }

    try {
      const fileResponse = await readModelFile(model.jobId, model.path);
      const updatedModel = { ...model, content: fileResponse.content };

      // Update the model in the list
      setDbtModels(prev =>
        prev.map(m => m.id === model.id ? updatedModel : m)
      );

      setSelectedModel(updatedModel);
    } catch (err) {
      console.error('Error loading model content:', err);
      setError(`Failed to load ${model.name}: ${err.response?.data?.detail || err.message}`);
    }
  };

  // Effect to load content when a model is clicked
  useEffect(() => {
    if (selectedModel && !selectedModel.content) {
      loadModelContent(selectedModel);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedModel?.id]);

  const handleDownloadModel = async () => {
    if (!selectedModel || !selectedModel.jobId) return;

    try {
      // If we already have the content, download it directly
      if (selectedModel.content) {
        const blob = new Blob([selectedModel.content], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = selectedModel.name;
        a.click();
        URL.revokeObjectURL(url);
      } else {
        // Otherwise, download the entire job results
        const blob = await downloadResults(selectedModel.jobId);
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `conversion_results_${selectedModel.jobId}.zip`;
        a.click();
        URL.revokeObjectURL(url);
      }
    } catch (err) {
      console.error('Download error:', err);
      setError('Failed to download model');
    }
  };

  const handleDownloadAll = async () => {
    if (dbtModels.length === 0) return;

    try {
      // Get unique job IDs
      const jobIds = [...new Set(dbtModels.map(m => m.jobId).filter(Boolean))];

      // Download results for each job
      for (const jId of jobIds) {
        const blob = await downloadResults(jId);
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `conversion_results_${jId}.zip`;
        a.click();
        URL.revokeObjectURL(url);

        // Small delay between downloads
        await new Promise(resolve => setTimeout(resolve, 500));
      }
    } catch (err) {
      console.error('Download error:', err);
      setError('Failed to download all models');
    }
  };

  return (
    <div className={`min-h-screen transition-colors duration-300 ${
  darkMode
    ? 'bg-slate-900 text-gray-200'
    : 'bg-gray-50 text-gray-900'
}`}>
  <header className={`border-b transition-colors ${
    darkMode
      ? 'bg-slate-800 border-slate-700'
      : 'bg-white border-gray-200 shadow-sm'
  }`}>
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="bg-gradient-to-r from-blue-500 to-blue-600 p-2 rounded-lg">
                <FiCode className="text-white text-2xl" />
              </div>
              <div>
                <h1 className={`text-2xl font-bold ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                  Informatica to DBT Converter
                </h1>
                <p className={`text-sm ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                  Transform XML workflows into DBT models
                </p>
              </div>
            </div>

            <div className="flex items-center space-x-4">
  <Link
    to="/about"
    className={`px-4 py-2 rounded-lg flex items-center space-x-2 font-medium transition-all ${
      darkMode
        ? 'bg-blue-600 text-white hover:bg-blue-700'
        : 'bg-blue-500 text-white hover:bg-blue-600'
    }`}
  >
    <FiInfo size={16} />
    <span>About</span>
  </Link>

  <button
    onClick={() => setDarkMode(!darkMode)}
    className={`p-3 rounded-lg transition-all hover:scale-110 ${
      darkMode
        ? 'bg-slate-700 text-yellow-400 hover:bg-slate-600'
        : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
    }`}
  >
    {darkMode ? <FiSun size={20} /> : <FiMoon size={20} />}
  </button>
</div>

          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className={`container mx-auto px-6 py-8 ${isProcessing ? 'pb-32' : ''}`}>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

          {/* Left Panel - File Upload */}
          <div className="lg:col-span-1 space-y-6">
            <div className={`rounded-xl shadow-2xl overflow-hidden transition-all animate-fade-in ${
              darkMode ? 'bg-slate-800/80 backdrop-blur-lg' : 'bg-white'
            }`}>
              <div className={`px-6 py-4 border-b ${darkMode ? 'border-slate-700 bg-slate-700/50' : 'border-gray-200 bg-gray-50'}`}>
                <h2 className={`text-lg font-semibold flex items-center ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                  <FiUpload className="mr-2" />
                  Upload XML Files
                </h2>
              </div>

              <div className="p-6">
                <FileUpload onFileUpload={handleFileUpload} darkMode={darkMode} />

                {/* Conversion Settings */}
                <div className="mt-6 space-y-3">
                  <h3 className={`text-sm font-medium ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>
                    Conversion Settings
                  </h3>

                  <div className="space-y-2">
                    <label className={`block text-xs ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                      Format Type
                    </label>
                    <select
                      value={conversionSettings.flavor}
                      onChange={(e) => setConversionSettings({...conversionSettings, flavor: e.target.value})}
                      className={`w-full px-3 py-2 rounded-lg text-sm ${
                        darkMode
                          ? 'bg-slate-700 text-gray-200 border-slate-600'
                          : 'bg-white text-gray-800 border-gray-300'
                      } border`}
                    >
                      <option value="powercenter">PowerCenter</option>
                      <option value="imx">IMX</option>
                    </select>
                  </div>

                  <div className="space-y-2">
                    <label className={`block text-xs ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                      LLM Provider
                    </label>
                    <select
                      value={conversionSettings.llm_provider}
                      onChange={(e) => setConversionSettings({...conversionSettings, llm_provider: e.target.value})}
                      disabled={conversionSettings.skip_llm}
                      className={`w-full px-3 py-2 rounded-lg text-sm ${
                        darkMode
                          ? 'bg-slate-700 text-gray-200 border-slate-600'
                          : 'bg-white text-gray-800 border-gray-300'
                      } border disabled:opacity-50`}
                    >
                      <option value="openai">OpenAI</option>
                      <option value="anthropic">Anthropic Claude</option>
                      <option value="gemini">Google Gemini</option>
                      <option value="triton">Triton</option>
                      <option value="stub">Stub (Testing)</option>
                    </select>
                  </div>

                  <div className="space-y-2">
                    <label className={`block text-xs ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                      Target Platform
                    </label>
                    <select
                      value={conversionSettings.target_platform}
                      onChange={(e) => setConversionSettings({...conversionSettings, target_platform: e.target.value})}
                      disabled={conversionSettings.skip_llm}
                      className={`w-full px-3 py-2 rounded-lg text-sm ${
                        darkMode
                          ? 'bg-slate-700 text-gray-200 border-slate-600'
                          : 'bg-white text-gray-800 border-gray-300'
                      } border disabled:opacity-50`}
                    >
                      <option value="snowflake">Snowflake</option>
                      <option value="bigquery">Google BigQuery</option>
                      <option value="spark">Apache Spark</option>
                    </select>
                  </div>

                  <div className="flex items-center space-x-2">
                    <input
                      type="checkbox"
                      id="skip-llm"
                      checked={conversionSettings.skip_llm}
                      onChange={(e) => setConversionSettings({...conversionSettings, skip_llm: e.target.checked})}
                      className="rounded"
                    />
                    <label
                      htmlFor="skip-llm"
                      className={`text-xs cursor-pointer ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}
                    >
                      Skip LLM (metadata only)
                    </label>
                  </div>
                </div>

                {/* Error Display */}
                {error && (
                  <div className={`mt-4 p-3 rounded-lg ${
                    darkMode ? 'bg-red-900/30 border border-red-700' : 'bg-red-50 border border-red-200'
                  }`}>
                    <div className="flex items-start space-x-2">
                      <FiAlertCircle className="text-red-500 mt-0.5 flex-shrink-0" />
                      <p className={`text-sm ${darkMode ? 'text-red-300' : 'text-red-700'}`}>
                        {error}
                      </p>
                    </div>
                    <button
                      onClick={() => setError(null)}
                      className={`mt-2 text-xs underline ${darkMode ? 'text-red-400' : 'text-red-600'}`}
                    >
                      Dismiss
                    </button>
                  </div>
                )}

                {uploadedFiles.length > 0 && (
                  <div className="mt-6 space-y-3">
                    <h3 className={`text-sm font-medium ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>
                      Uploaded Files ({uploadedFiles.length})
                    </h3>
                    <div className="space-y-2 max-h-60 overflow-y-auto">
                      {uploadedFiles.map(file => (
                        <div
                          key={file.id}
                          onClick={() => setSelectedFile(file)}
                          className={`p-3 rounded-lg cursor-pointer transition-all ${
                            selectedFile?.id === file.id
                              ? darkMode
                                ? 'bg-blue-600 text-white'
                                : 'bg-blue-500 text-white'
                              : darkMode
                                ? 'bg-slate-700 hover:bg-slate-600 text-gray-200'
                                : 'bg-gray-100 hover:bg-gray-200 text-gray-800'
                          }`}
                        >
                          <div className="flex items-center justify-between">
                            <div className="flex items-center space-x-2">
                              <FiFile size={16} />
                              <span className="text-sm font-medium truncate">{file.name}</span>
                            </div>
                            <span className="text-xs opacity-75">
                              {(file.size / 1024).toFixed(1)} KB
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>

                    <button
                      type="button"
                      onClick={handleProcessFiles}
                      disabled={isProcessing}
                      className={`w-full mt-4 px-4 py-3 rounded-lg font-medium transition-all ${
                        isProcessing
                          ? 'bg-gray-400 cursor-not-allowed'
                          : 'bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 text-white shadow-lg hover:shadow-xl'
                      }`}
                    >
                      {isProcessing ? (
                        <span className="flex items-center justify-center">
                          <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                          </svg>
                          Processing...
                        </span>
                      ) : (
                        'Generate DBT Models'
                      )}
                    </button>
                  </div>
                )}
              </div>
            </div>


            {/* Generated Models List */}
            {dbtModels.length > 0 && (
              <div className={`rounded-xl shadow-2xl overflow-hidden transition-all animate-slide-up ${
                darkMode ? 'bg-slate-800/80 backdrop-blur-lg' : 'bg-white'
              }`}>
                <div className={`px-6 py-4 border-b ${darkMode ? 'border-slate-700 bg-slate-700/50' : 'border-gray-200 bg-gray-50'}`}>
                  <div className="flex items-center justify-between">
                    <h2 className={`text-lg font-semibold flex items-center ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                      <FiCode className="mr-2" />
                      DBT Models ({dbtModels.length})
                    </h2>
                    <button
                      onClick={handleDownloadAll}
                       className={`px-4 py-2 rounded-lg font-medium transition-all shadow-sm ${
    darkMode
      ? 'bg-blue-600 hover:bg-blue-500 text-white'
      : 'bg-blue-600 hover:bg-blue-700 text-white'
  }`}
                      title="Download All"
                    >
                      <FiDownload className={darkMode ? 'text-gray-300' : 'text-gray-600'} />
                    </button>
                  </div>
                </div>

                <div className="p-4 space-y-2 max-h-80 overflow-y-auto">
                  {dbtModels.map(model => (
                    <div
                      key={model.id}
                      onClick={() => setSelectedModel(model)}
                      className={`p-3 rounded-lg cursor-pointer transition-all ${
                        selectedModel?.id === model.id
                          ? darkMode
                            ? 'bg-purple-600 text-white'
                            : 'bg-purple-500 text-white'
                          : darkMode
                            ? 'bg-slate-700 hover:bg-slate-600 text-gray-200'
                            : 'bg-gray-100 hover:bg-gray-200 text-gray-800'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-medium">{model.name}</span>
                        <FiCode size={16} />
                      </div>
                      <span className="text-xs opacity-75">From: {model.fileName}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

          </div>

          {/* Right Panel - Main Content with Tabs */}
          <div className="lg:col-span-2">
            <div className={`rounded-xl shadow-2xl overflow-hidden h-[calc(100vh-12rem)] transition-all animate-fade-in ${
              darkMode ? 'bg-slate-800/80 backdrop-blur-lg' : 'bg-white'
            }`}>
              {/* Tab Navigation */}
              <div className={`border-b ${darkMode ? 'border-slate-700' : 'border-gray-200'}`}>
                <div className="flex">
                  <button
                    onClick={() => setActiveTab('models')}
                    className={`px-6 py-4 font-medium transition-all ${
                      activeTab === 'models'
                        ? darkMode
                          ? 'bg-slate-700/50 text-white border-b-2 border-blue-500'
                          : 'bg-gray-50 text-gray-900 border-b-2 border-blue-500'
                        : darkMode
                          ? 'text-gray-400 hover:text-gray-200'
                          : 'text-gray-600 hover:text-gray-900'
                    }`}
                  >
                    <div className="flex items-center space-x-2">
                      <FiCode size={18} />
                      <span>DBT Models</span>
                      {dbtModels.length > 0 && (
                        <span className={`ml-2 px-2 py-0.5 rounded-full text-xs ${
                          darkMode ? 'bg-slate-600' : 'bg-gray-200'
                        }`}>
                          {dbtModels.length}
                        </span>
                      )}
                    </div>
                  </button>

                  {accuracyScore && (
                    <button
                      onClick={() => setActiveTab('accuracy')}
                      className={`px-6 py-4 font-medium transition-all ${
                        activeTab === 'accuracy'
                          ? darkMode
                            ? 'bg-slate-700/50 text-white border-b-2 border-blue-500'
                            : 'bg-gray-50 text-gray-900 border-b-2 border-blue-500'
                          : darkMode
                            ? 'text-gray-400 hover:text-gray-200'
                            : 'text-gray-600 hover:text-gray-900'
                      }`}
                    >
                      <div className="flex items-center space-x-2">
                 
                        <span>Accuracy Score</span>
                        <span className={`ml-2 px-2 py-0.5 rounded-full text-xs font-bold ${
                          accuracyScore.total_score >= 90 ? 'bg-green-500 text-white' :
                          accuracyScore.total_score >= 80 ? 'bg-blue-500 text-white' :
                          accuracyScore.total_score >= 70 ? 'bg-yellow-500 text-white' :
                          'bg-red-500 text-white'
                        }`}>
                          {accuracyScore.total_score.toFixed(0)}%
                        </span>
                      </div>
                    </button>
                  )}

                  {reportContent && (
                    <button
                      onClick={() => setActiveTab('report')}
                      className={`px-6 py-4 font-medium transition-all ${
                        activeTab === 'report'
                          ? darkMode
                            ? 'bg-slate-700/50 text-white border-b-2 border-blue-500'
                            : 'bg-gray-50 text-gray-900 border-b-2 border-blue-500'
                          : darkMode
                            ? 'text-gray-400 hover:text-gray-200'
                            : 'text-gray-600 hover:text-gray-900'
                      }`}
                    >
                      <div className="flex items-center space-x-2">
                        <FiFile size={18} />
                        <span>Report</span>
                      </div>
                    </button>
                  )}
                </div>
              </div>

              {/* Tab Header with Actions */}
              {activeTab === 'models' && (
                <div className={`px-6 py-4 border-b flex items-center justify-between ${
                  darkMode ? 'border-slate-700 bg-slate-700/50' : 'border-gray-200 bg-gray-50'
                }`}>
                  <h2 className={`text-lg font-semibold ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                    {selectedModel ? selectedModel.name : 'DBT Model Editor'}
                  </h2>
                  {selectedModel && (
                    <button
                      onClick={handleDownloadModel}
                      className={`px-4 py-2 rounded-lg flex items-center space-x-2 transition-all ${
                        darkMode
                          ? 'bg-blue-600 hover:bg-blue-700 text-white'
                          : 'bg-blue-500 hover:bg-blue-600 text-white'
                      }`}
                    >
                      <FiDownload size={16} />
                      <span>Download</span>
                    </button>
                  )}
                </div>
              )}

              {/* Tab Content */}
              <div className="h-[calc(100%-8rem)] overflow-auto">
                {activeTab === 'models' && (
                  selectedModel ? (
                    <Editor
                      height="100%"
                      defaultLanguage="sql"
                      value={selectedModel.content}
                      theme={darkMode ? 'vs-dark' : 'light'}
                      options={{
                        minimap: { enabled: true },
                        fontSize: 14,
                        lineNumbers: 'on',
                        roundedSelection: true,
                        scrollBeyondLastLine: false,
                        readOnly: false,
                        automaticLayout: true,
                        padding: { top: 16, bottom: 16 },
                      }}
                    />
                  ) : (
                    <div className={`h-full flex items-center justify-center ${
                      darkMode ? 'text-gray-400' : 'text-gray-500'
                    }`}>
                      <div className="text-center space-y-4">
                        <FiCode size={64} className="mx-auto opacity-50" />
                        <p className="text-lg">Upload XML files and generate DBT models to see them here</p>
                      </div>
                    </div>
                  )
                )}

                {activeTab === 'accuracy' && accuracyScore && (
                  <div className="p-8">
                    {/* Disclaimers */}
                    <div className={`mb-6 p-4 rounded-lg border ${
                      darkMode ? 'bg-yellow-900/20 border-yellow-700' : 'bg-yellow-50 border-yellow-200'
                    }`}>
                      <div className="flex items-start space-x-3">
                        <FiAlertCircle className="text-yellow-600 mt-1 flex-shrink-0" size={20} />
                        <div className={`text-sm ${darkMode ? 'text-yellow-200' : 'text-yellow-800'}`}>
                          <p className="font-semibold mb-2">Important Notes:</p>
                          <ul className="list-disc list-inside space-y-1">
                            {xmlLineCount > 5000 && (
                              <li>Your XML file has <strong>{xmlLineCount.toLocaleString()} lines</strong>. Files larger than 5,000 lines may have some inaccuracies in conversion.</li>
                            )}
                            <li>Human intervention will be needed to resolve runtime errors, particularly typos in variable names and field references.</li>
                            <li>Please review and test generated SQL before deploying to production.</li>
                            <li>The accuracy score is an estimate based on structural completeness, not semantic correctness.</li>
                            <li>Please make sure to use the contents between "-- LLM SUGGESTION START" and "-- LLM SUGGESTION END " </li>
                          </ul>
                        </div>
                      </div>
                    </div>

                    {/* Overall Score Card */}
                    <div className={`p-8 rounded-xl mb-8 shadow-lg ${
                      accuracyScore.total_score >= 90 ? darkMode ? 'bg-green-900/30 border-2 border-green-600' : 'bg-green-100 border-2 border-green-500' :
                      accuracyScore.total_score >= 80 ? darkMode ? 'bg-blue-900/30 border-2 border-blue-600' : 'bg-blue-100 border-2 border-blue-500' :
                      accuracyScore.total_score >= 70 ? darkMode ? 'bg-yellow-900/30 border-2 border-yellow-600' : 'bg-yellow-100 border-2 border-yellow-500' :
                      darkMode ? 'bg-red-900/30 border-2 border-red-600' : 'bg-red-100 border-2 border-red-500'
                    }`}>
                      <div className="flex items-center justify-between">
                        <div>
                          <div className="text-6xl font-bold mb-2">{accuracyScore.total_score.toFixed(1)}%</div>
                          <div className="text-2xl font-semibold mb-2">{accuracyScore.grade}</div>
                          <div className={`text-lg ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>
                            {accuracyScore.summary}
                          </div>
                        </div>
                        <div className="text-8xl opacity-20">
                          {accuracyScore.total_score >= 90 ? '' :
                           accuracyScore.total_score >= 80 ? '' :
                           accuracyScore.total_score >= 70 ? '⚠️' : '❌'}
                        </div>
                      </div>
                    </div>

                    {/* Detailed Breakdown Table */}
                    <div className={`rounded-xl overflow-hidden border ${
                      darkMode ? 'border-slate-700' : 'border-gray-200'
                    }`}>
                      <table className="w-full">
                        <thead className={darkMode ? 'bg-slate-700' : 'bg-gray-100'}>
                          <tr>
                            <th className={`text-left py-4 px-6 font-semibold ${darkMode ? 'text-gray-200' : 'text-gray-800'}`}>
                              Parameter
                            </th>
                            <th className={`text-center py-4 px-6 font-semibold ${darkMode ? 'text-gray-200' : 'text-gray-800'}`}>
                              Score
                            </th>
                            <th className={`text-left py-4 px-6 font-semibold ${darkMode ? 'text-gray-200' : 'text-gray-800'}`}>
                              Details & Justification
                            </th>
                          </tr>
                        </thead>
                        <tbody>
                          {accuracyScore.breakdown.map((item, idx) => (
                            <tr key={idx} className={`border-t ${darkMode ? 'border-slate-700' : 'border-gray-200'} ${
                              darkMode ? 'hover:bg-slate-700/30' : 'hover:bg-gray-50'
                            }`}>
                              <td className={`py-4 px-6 font-medium ${darkMode ? 'text-gray-200' : 'text-gray-800'}`}>
                                <div className="flex items-center space-x-2">
                                  <span className="text-2xl">
                                    {item.percentage >= 90 ? '' :
                                     item.percentage >= 70 ? '' :
                                     item.percentage >= 50 ? '' : ''}
                                  </span>
                                  <span>{item.parameter}</span>
                                </div>
                              </td>
                              <td className="py-4 px-6 text-center">
                                <div className="flex flex-col items-center">
                                  <span className={`text-2xl font-bold ${
                                    item.percentage >= 90 ? 'text-green-600 dark:text-green-400' :
                                    item.percentage >= 70 ? 'text-blue-600 dark:text-blue-400' :
                                    item.percentage >= 50 ? 'text-yellow-600 dark:text-yellow-400' :
                                    'text-red-600 dark:text-red-400'
                                  }`}>
                                    {item.score.toFixed(1)}<span className="text-lg">/{item.max_score.toFixed(1)}</span>
                                  </span>
                                  <span className={`text-sm font-semibold ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>
                                    ({item.percentage.toFixed(0)}%)
                                  </span>
                                </div>
                              </td>
                              <td className={`py-4 px-6 ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>
                                <div className="space-y-2">
                                  <div className="font-medium">{item.details}</div>
                                  <div className={`text-sm italic ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                                    {item.justification}
                                  </div>
                                </div>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                )}

                {activeTab === 'report' && reportContent && (
                  <div className="p-8">
                    <div className={`prose ${darkMode ? 'prose-invert' : ''} max-w-none`}>
                      <div className={`p-6 rounded-lg font-mono text-sm leading-relaxed ${
                        darkMode ? 'bg-slate-900' : 'bg-gray-50'
                      }`}>
                        <pre className={`whitespace-pre-wrap ${darkMode ? 'text-gray-300' : 'text-gray-800'}`}>
                          {reportContent}
                        </pre>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Horizontal Workflow at Bottom */}
      {isProcessing && workflowStages.length > 0 && (
        <HorizontalWorkflow
          currentStage={workflowStage}
          stages={workflowStages}
          darkMode={darkMode}
        />
      )}
    </div>
  );
};

export default Dashboard;
