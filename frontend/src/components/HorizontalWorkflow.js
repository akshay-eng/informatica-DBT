import { FiCheck, FiLoader } from 'react-icons/fi';

const HorizontalWorkflow = ({ currentStage, stages, darkMode }) => {
  const getStageStatus = (index) => {
    if (index < currentStage) return 'completed';
    if (index === currentStage) return 'active';
    return 'pending';
  };

  const progress = stages.length > 0 ? ((currentStage / stages.length) * 100) : 0;

  return (
    <div className={`fixed bottom-0 left-0 right-0 z-50 transition-all ${
      darkMode ? 'bg-slate-900/95 backdrop-blur-lg border-t border-slate-700' : 'bg-white/95 backdrop-blur-lg border-t border-gray-200'
    } shadow-2xl`}>
      {/* Progress Bar */}
      <div className="w-full h-1 bg-gradient-to-r from-blue-500 via-purple-500 to-pink-500 relative overflow-hidden">
        <div
          className="absolute inset-0 bg-gradient-to-r from-blue-600 via-purple-600 to-pink-600 transition-all duration-500 ease-out"
          style={{
            width: `${Math.min(progress, 100)}%`,
            boxShadow: '0 0 20px rgba(147, 51, 234, 0.5)'
          }}
        />
      </div>

      <div className="container mx-auto px-6 py-4">
        <div className="flex items-center justify-between space-x-4 overflow-x-auto">
          {stages.map((stage, index) => {
            const status = getStageStatus(index);
            const isLast = index === stages.length - 1;

            return (
              <div key={index} className="flex items-center flex-shrink-0">
                {/* Stage Item */}
                <div className="flex items-center space-x-3">
                  {/* Icon Circle */}
                  <div
                    className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center transition-all ${
                      status === 'completed'
                        ? 'bg-green-500 text-white scale-100'
                        : status === 'active'
                        ? darkMode
                          ? 'bg-blue-600 text-white scale-110 shadow-lg shadow-blue-500/50'
                          : 'bg-blue-500 text-white scale-110 shadow-lg shadow-blue-500/50'
                        : darkMode
                        ? 'bg-slate-700 text-gray-500'
                        : 'bg-gray-200 text-gray-400'
                    }`}
                  >
                    {status === 'completed' ? (
                      <FiCheck size={20} className="animate-bounce-once" />
                    ) : status === 'active' ? (
                      <FiLoader size={20} className="animate-spin" />
                    ) : (
                      <span className="text-sm font-medium">{index + 1}</span>
                    )}
                  </div>

                  {/* Stage Info */}
                  <div className="flex flex-col">
                    <h4
                      className={`text-sm font-semibold whitespace-nowrap ${
                        status === 'active'
                          ? darkMode
                            ? 'text-blue-400'
                            : 'text-blue-600'
                          : status === 'completed'
                          ? darkMode
                            ? 'text-green-400'
                            : 'text-green-600'
                          : darkMode
                          ? 'text-gray-500'
                          : 'text-gray-400'
                      }`}
                    >
                      {stage.name}
                    </h4>

                    {/* Show output or duration for completed stages */}
                    {status === 'completed' && stage.duration && (
                      <span className={`text-xs ${darkMode ? 'text-gray-500' : 'text-gray-500'}`}>
                        {stage.duration}
                      </span>
                    )}

                    {/* Show description for active stage */}
                    {status === 'active' && (
                      <span className={`text-xs ${darkMode ? 'text-gray-400' : 'text-gray-600'} animate-pulse`}>
                        {stage.description}
                      </span>
                    )}
                  </div>
                </div>

                {/* Connecting Arrow */}
                {!isLast && (
                  <div className="mx-4 flex items-center">
                    <div
                      className={`w-8 h-0.5 transition-all ${
                        status === 'completed'
                          ? 'bg-green-500'
                          : darkMode
                          ? 'bg-slate-600'
                          : 'bg-gray-300'
                      }`}
                    />
                    <svg
                      className={`w-3 h-3 transition-all ${
                        status === 'completed'
                          ? 'text-green-500'
                          : darkMode
                          ? 'text-slate-600'
                          : 'text-gray-300'
                      }`}
                      fill="currentColor"
                      viewBox="0 0 20 20"
                    >
                      <path
                        fillRule="evenodd"
                        d="M10.293 3.293a1 1 0 011.414 0l6 6a1 1 0 010 1.414l-6 6a1 1 0 01-1.414-1.414L14.586 11H3a1 1 0 110-2h11.586l-4.293-4.293a1 1 0 010-1.414z"
                        clipRule="evenodd"
                      />
                    </svg>
                  </div>
                )}
              </div>
            );
          })}

          {/* Overall Progress Indicator */}
          <div className={`flex-shrink-0 ml-6 px-4 py-2 rounded-lg ${
            darkMode ? 'bg-slate-800' : 'bg-gray-100'
          }`}>
            <div className="text-center">
              <div className={`text-2xl font-bold ${
                darkMode ? 'text-blue-400' : 'text-blue-600'
              }`}>
                {Math.round(progress)}%
              </div>
              <div className={`text-xs ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                Complete
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default HorizontalWorkflow;
