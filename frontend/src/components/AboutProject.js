import { FiArrowLeft, FiLayers, FiGitBranch, FiCpu, FiFileText, FiCheckCircle } from 'react-icons/fi';
import { useNavigate } from 'react-router-dom';
const AboutProject = ({ darkMode, onBack }) => {

    const navigate = useNavigate();
    const handleBack = () => {
    navigate('/'); // Navigates to root path
  };

  return (
    <div className={`min-h-screen transition-colors duration-300 ${
      darkMode ? 'bg-gradient-to-br from-gray-900 via-slate-900 to-gray-800' : 'bg-gradient-to-br from-blue-50 via-white to-purple-50'
    }`}>
      {/* Header */}
      <header className={`border-b transition-colors ${
        darkMode ? 'bg-slate-800/50 border-slate-700 backdrop-blur-lg' : 'bg-white/50 border-gray-200 backdrop-blur-lg'
      }`}>
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center space-x-4">
            <button
              onClick={handleBack}
              className={`p-2 rounded-lg transition-all hover:scale-110 ${
                darkMode ? 'bg-slate-700 hover:bg-slate-600' : 'bg-gray-200 hover:bg-gray-300'
              }`}
            >
              <FiArrowLeft size={20} className={darkMode ? 'text-white' : 'text-gray-900'} />
            </button>
            <div>
              <h1 className={`text-2xl font-bold ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                About This Project
              </h1>
              <p className={`text-sm ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                Understanding the Informatica to DBT conversion process
              </p>
            </div>
          </div>
        </div>
      </header>

      {/* Content */}
      <div className="container mx-auto px-6 py-8 max-w-5xl">
        <div className="space-y-8">

          {/* Introduction */}
          <section className={`rounded-xl shadow-2xl p-8 ${
            darkMode ? 'bg-slate-800/80 backdrop-blur-lg' : 'bg-white'
          }`}>
            <h2 className={`text-2xl font-bold mb-4 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
              What Does This Tool Do?
            </h2>
            <p className={`text-lg leading-relaxed ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>
              This tool helps you <span className="font-semibold text-blue-500">automatically convert</span> your old Informatica data transformation workflows
              into modern <span className="font-semibold text-purple-500">DBT (Data Build Tool)</span> models. Think of it as a translator that speaks both
              "old data language" (Informatica) and "new data language" (DBT).
            </p>
          </section>

          {/* What is Informatica */}
          <section className={`rounded-xl shadow-2xl p-8 ${
            darkMode ? 'bg-slate-800/80 backdrop-blur-lg' : 'bg-white'
          }`}>
            <div className="flex items-start space-x-4">
              <div className={`p-3 rounded-lg ${darkMode ? 'bg-blue-600' : 'bg-blue-500'}`}>
                <FiLayers className="text-white text-2xl" />
              </div>
              <div className="flex-1">
                <h2 className={`text-2xl font-bold mb-4 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                  What is Informatica?
                </h2>
                <p className={`leading-relaxed mb-4 ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>
                  <strong>Informatica</strong> is a traditional data integration tool that companies have used for decades to move and transform data.
                  It creates visual workflows (think of them as flowcharts) that describe how data should be processed.
                </p>

                <div className="mt-6 space-y-4">
                  <h3 className={`text-lg font-semibold ${darkMode ? 'text-blue-400' : 'text-blue-600'}`}>
                    Two Types of Informatica Files:
                  </h3>

                  <div className={`p-4 rounded-lg ${darkMode ? 'bg-slate-700' : 'bg-gray-50'}`}>
                    <h4 className={`font-semibold mb-2 ${darkMode ? 'text-green-400' : 'text-green-600'}`}>
                      1. PowerCenter (.xml)
                    </h4>
                    <p className={`text-sm ${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                      The older, traditional version of Informatica. It's like the "classic" edition that many companies still use.
                      PowerCenter files contain complex transformations written in a specific format that's been around for years.
                    </p>
                    <p className={`text-xs mt-2 ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>
                      <strong>Used for:</strong> Batch processing, data warehousing, complex ETL workflows
                    </p>
                  </div>

                  <div className={`p-4 rounded-lg ${darkMode ? 'bg-slate-700' : 'bg-gray-50'}`}>
                    <h4 className={`font-semibold mb-2 ${darkMode ? 'text-purple-400' : 'text-purple-600'}`}>
                      2. IICS/IMX (.xml)
                    </h4>
                    <p className={`text-sm ${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                      The newer, cloud-based version called "Informatica Intelligent Cloud Services" (IICS). It's like the "modern" edition
                      designed for cloud environments. IMX files are similar but structured differently for cloud-native processing.
                    </p>
                    <p className={`text-xs mt-2 ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>
                      <strong>Used for:</strong> Cloud data integration, real-time processing, modern data platforms
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </section>

          {/* What is DBT */}
          <section className={`rounded-xl shadow-2xl p-8 ${
            darkMode ? 'bg-slate-800/80 backdrop-blur-lg' : 'bg-white'
          }`}>
            <div className="flex items-start space-x-4">
              <div className={`p-3 rounded-lg ${darkMode ? 'bg-purple-600' : 'bg-purple-500'}`}>
                <FiGitBranch className="text-white text-2xl" />
              </div>
              <div className="flex-1">
                <h2 className={`text-2xl font-bold mb-4 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                  What is DBT?
                </h2>
                <p className={`leading-relaxed mb-4 ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>
                  <strong>DBT (Data Build Tool)</strong> is a modern way to transform data directly in your data warehouse using SQL.
                  Instead of visual workflows, you write SQL code that's version-controlled, tested, and documented—just like software developers
                  write code.
                </p>

                <div className={`p-4 rounded-lg ${darkMode ? 'bg-slate-700' : 'bg-gray-50'}`}>
                  <h4 className={`font-semibold mb-2 ${darkMode ? 'text-purple-400' : 'text-purple-600'}`}>
                    Why Companies Are Moving to DBT:
                  </h4>
                  <ul className={`space-y-2 text-sm ${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                    <li className="flex items-start space-x-2">
                      <span className="text-green-500 mt-0.5">✓</span>
                      <span><strong>Easier to maintain:</strong> SQL code is simpler than complex visual workflows</span>
                    </li>
                    <li className="flex items-start space-x-2">
                      <span className="text-green-500 mt-0.5">✓</span>
                      <span><strong>Version control:</strong> Track changes using Git, like software code</span>
                    </li>
                    <li className="flex items-start space-x-2">
                      <span className="text-green-500 mt-0.5">✓</span>
                      <span><strong>Built-in testing:</strong> Automatically test your data quality</span>
                    </li>
                    <li className="flex items-start space-x-2">
                      <span className="text-green-500 mt-0.5">✓</span>
                      <span><strong>Documentation:</strong> Auto-generate documentation for your data</span>
                    </li>
                    <li className="flex items-start space-x-2">
                      <span className="text-green-500 mt-0.5">✓</span>
                      <span><strong>Cost-effective:</strong> No expensive licenses, runs in your data warehouse</span>
                    </li>
                  </ul>
                </div>
              </div>
            </div>
          </section>

          {/* How It Works */}
          <section className={`rounded-xl shadow-2xl p-8 ${
            darkMode ? 'bg-slate-800/80 backdrop-blur-lg' : 'bg-white'
          }`}>
            <div className="flex items-start space-x-4 mb-6">
              <div className={`p-3 rounded-lg ${darkMode ? 'bg-green-600' : 'bg-green-500'}`}>
                <FiCpu className="text-white text-2xl" />
              </div>
              <div>
                <h2 className={`text-2xl font-bold mb-2 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                  How Does The Conversion Work?
                </h2>
                <p className={`${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>
                  The conversion happens in several smart steps:
                </p>
              </div>
            </div>

            <div className="space-y-6">
              {/* Step 1 */}
              <div className={`p-6 rounded-lg border-l-4 border-blue-500 ${
                darkMode ? 'bg-slate-700/50' : 'bg-blue-50'
              }`}>
                <div className="flex items-start space-x-4">
                  <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center font-bold ${
                    darkMode ? 'bg-blue-600 text-white' : 'bg-blue-500 text-white'
                  }`}>
                    1
                  </div>
                  <div className="flex-1">
                    <h3 className={`text-lg font-semibold mb-2 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                      📤 Upload XML File
                    </h3>
                    <p className={`${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                      You upload your Informatica XML file (either PowerCenter or IMX format). This file contains all your transformation
                      logic—how data moves, changes, and combines.
                    </p>
                  </div>
                </div>
              </div>

              {/* Step 2 */}
              <div className={`p-6 rounded-lg border-l-4 border-purple-500 ${
                darkMode ? 'bg-slate-700/50' : 'bg-purple-50'
              }`}>
                <div className="flex items-start space-x-4">
                  <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center font-bold ${
                    darkMode ? 'bg-purple-600 text-white' : 'bg-purple-500 text-white'
                  }`}>
                    2
                  </div>
                  <div className="flex-1">
                    <h3 className={`text-lg font-semibold mb-2 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                      🔍 Parse & Extract
                    </h3>
                    <p className={`${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                      The tool reads the XML file and extracts all the important information: table names, column names, transformation rules,
                      filters, joins, aggregations, and more. It's like reading a recipe and listing all the ingredients and steps.
                    </p>
                  </div>
                </div>
              </div>

              {/* Step 3 */}
              <div className={`p-6 rounded-lg border-l-4 border-green-500 ${
                darkMode ? 'bg-slate-700/50' : 'bg-green-50'
              }`}>
                <div className="flex items-start space-x-4">
                  <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center font-bold ${
                    darkMode ? 'bg-green-600 text-white' : 'bg-green-500 text-white'
                  }`}>
                    3
                  </div>
                  <div className="flex-1">
                    <h3 className={`text-lg font-semibold mb-2 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                      🕸️ Build Dependency Graph
                    </h3>
                    <p className={`${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                      The tool maps out how all your transformations connect to each other. It figures out which tables feed into which
                      transformations, creating a "family tree" of your data flow. This helps understand the order in which things should happen.
                    </p>
                  </div>
                </div>
              </div>

              {/* Step 4 */}
              <div className={`p-6 rounded-lg border-l-4 border-yellow-500 ${
                darkMode ? 'bg-slate-700/50' : 'bg-yellow-50'
              }`}>
                <div className="flex items-start space-x-4">
                  <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center font-bold ${
                    darkMode ? 'bg-yellow-600 text-white' : 'bg-yellow-500 text-white'
                  }`}>
                    4
                  </div>
                  <div className="flex-1">
                    <h3 className={`text-lg font-semibold mb-2 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                      🤖 AI-Powered Conversion (Optional)
                    </h3>
                    <p className={`mb-3 ${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                      If you enable LLM (Large Language Model) processing, artificial intelligence reads the transformation logic and
                      converts it into clean, modern SQL code. The AI understands both Informatica's way of doing things and DBT's best practices.
                    </p>
                    <div className={`p-3 rounded-lg ${darkMode ? 'bg-slate-600' : 'bg-white'}`}>
                      <p className={`text-sm font-medium mb-2 ${darkMode ? 'text-yellow-400' : 'text-yellow-600'}`}>
                        Without AI (Skip LLM):
                      </p>
                      <p className={`text-sm ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                        You still get the metadata and dependency graph, which helps you manually create DBT models. Think of it as
                        getting a detailed outline instead of the full essay.
                      </p>
                    </div>
                  </div>
                </div>
              </div>

              {/* Step 5 */}
              <div className={`p-6 rounded-lg border-l-4 border-pink-500 ${
                darkMode ? 'bg-slate-700/50' : 'bg-pink-50'
              }`}>
                <div className="flex items-start space-x-4">
                  <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center font-bold ${
                    darkMode ? 'bg-pink-600 text-white' : 'bg-pink-500 text-white'
                  }`}>
                    5
                  </div>
                  <div className="flex-1">
                    <h3 className={`text-lg font-semibold mb-2 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                      ✨ Generate DBT Models
                    </h3>
                    <p className={`${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                      The tool creates actual DBT model files (`.sql` files) with proper SQL code, following DBT best practices.
                      Each model includes comments, proper formatting, and is organized by layers (staging, intermediate, marts).
                    </p>
                  </div>
                </div>
              </div>

              {/* Step 6 */}
              <div className={`p-6 rounded-lg border-l-4 border-indigo-500 ${
                darkMode ? 'bg-slate-700/50' : 'bg-indigo-50'
              }`}>
                <div className="flex items-start space-x-4">
                  <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center font-bold ${
                    darkMode ? 'bg-indigo-600 text-white' : 'bg-indigo-500 text-white'
                  }`}>
                    6
                  </div>
                  <div className="flex-1">
                    <h3 className={`text-lg font-semibold mb-2 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                      💾 Download & Use
                    </h3>
                    <p className={`${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                      You can view the generated SQL code right in the browser, download individual models, or download everything as a
                      ZIP file. These files are ready to use in your DBT project!
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </section>

          {/* Technical Details */}
          {/* <section className={`rounded-xl shadow-2xl p-8 ${
            darkMode ? 'bg-slate-800/80 backdrop-blur-lg' : 'bg-white'
          }`}>
            <div className="flex items-start space-x-4">
              <div className={`p-3 rounded-lg ${darkMode ? 'bg-orange-600' : 'bg-orange-500'}`}>
                <FiFileText className="text-white text-2xl" />
              </div>
              <div className="flex-1">
                <h2 className={`text-2xl font-bold mb-4 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                  What Gets Converted?
                </h2>

                <div className="space-y-4">
                  <div className={`p-4 rounded-lg ${darkMode ? 'bg-slate-700' : 'bg-gray-50'}`}>
                    <h4 className={`font-semibold mb-2 ${darkMode ? 'text-green-400' : 'text-green-600'}`}>
                      ✓ Successfully Converted:
                    </h4>
                    <ul className={`space-y-1 text-sm ${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                      <li>• Source and target table definitions</li>
                      <li>• Filter conditions (WHERE clauses)</li>
                      <li>• Join operations (INNER, LEFT, RIGHT)</li>
                      <li>• Aggregations (GROUP BY, SUM, COUNT, etc.)</li>
                      <li>• Column transformations and calculations</li>
                      <li>• Data type mappings</li>
                      <li>• Expression transformations</li>
                      <li>• Lookup transformations</li>
                    </ul>
                  </div>

                  <div className={`p-4 rounded-lg ${darkMode ? 'bg-slate-700' : 'bg-gray-50'}`}>
                    <h4 className={`font-semibold mb-2 ${darkMode ? 'text-yellow-400' : 'text-yellow-600'}`}>
                      ⚠️ May Need Manual Review:
                    </h4>
                    <ul className={`space-y-1 text-sm ${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                      <li>• Complex custom transformations</li>
                      <li>• Stored procedure calls</li>
                      <li>• Error handling logic</li>
                      <li>• Performance optimizations</li>
                      <li>• Very complex business rules</li>
                    </ul>
                  </div>
                </div>
              </div>
            </div>
          </section> */}

          {/* Benefits */}
          <section className={`rounded-xl shadow-2xl p-8 ${
            darkMode ? 'bg-slate-800/80 backdrop-blur-lg' : 'bg-white'
          }`}>
            <div className="flex items-start space-x-4">
              <div className={`p-3 rounded-lg ${darkMode ? 'bg-teal-600' : 'bg-teal-500'}`}>
                <FiCheckCircle className="text-white text-2xl" />
              </div>
              <div className="flex-1">
                <h2 className={`text-2xl font-bold mb-4 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                  Why Use This Tool?
                </h2>

                <div className="grid md:grid-cols-2 gap-4">
                  <div className={`p-4 rounded-lg ${darkMode ? 'bg-slate-700' : 'bg-gray-50'}`}>
                    <h4 className={`font-semibold mb-2 text-teal-500`}>⚡ Speed</h4>
                    <p className={`text-sm ${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                      Convert years of Informatica workflows in minutes instead of months of manual rewriting
                    </p>
                  </div>

                  <div className={`p-4 rounded-lg ${darkMode ? 'bg-slate-700' : 'bg-gray-50'}`}>
                    <h4 className={`font-semibold mb-2 text-teal-500`}>🎯 Accuracy</h4>
                    <p className={`text-sm ${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                      Reduce human error by automatically translating complex transformation logic
                    </p>
                  </div>

                  <div className={`p-4 rounded-lg ${darkMode ? 'bg-slate-700' : 'bg-gray-50'}`}>
                    <h4 className={`font-semibold mb-2 text-teal-500`}>💰 Cost Savings</h4>
                    <p className={`text-sm ${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                      Avoid expensive licensing fees and reduce the time spent on migration projects
                    </p>
                  </div>

                  <div className={`p-4 rounded-lg ${darkMode ? 'bg-slate-700' : 'bg-gray-50'}`}>
                    <h4 className={`font-semibold mb-2 text-teal-500`}>📚 Documentation</h4>
                    <p className={`text-sm ${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                      Get clean, readable SQL code that's easier to understand and maintain
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </section>

          {/* Getting Started */}
          <section className={`rounded-xl shadow-2xl p-8 ${
            darkMode ? 'bg-gradient-to-r from-blue-600 to-blue-600' : 'bg-gradient-to-r from-blue-500 to-purple-500'
          } text-white`}>
            <h2 className="text-2xl font-bold mb-4">Ready to Get Started?</h2>
            <p className="mb-6">
              Simply upload your Informatica XML file (PowerCenter or IMX), choose your settings, and let the AI do the heavy lifting!
            </p>
            <button
              onClick={handleBack}
              className="px-6 py-3 bg-white text-blue-600 rounded-lg font-semibold hover:bg-gray-100 transition-all"
            >
              Go to Converter →
            </button>
          </section>

        </div>
      </div>
    </div>
  );
};

export default AboutProject;
