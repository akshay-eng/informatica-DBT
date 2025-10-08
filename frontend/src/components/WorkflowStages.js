import { FiCheck, FiLoader } from 'react-icons/fi';

const WorkflowStages = ({ currentStage, stages, darkMode }) => {
  const getStageStatus = (index) => {
    if (index < currentStage) return 'completed';
    if (index === currentStage) return 'active';
    return 'pending';
  };

  return (
    <div className="space-y-4">
      <h3 className={`text-sm font-medium ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>
        Processing Workflow
      </h3>

      <div className="relative">
        {stages.map((stage, index) => {
          const status = getStageStatus(index);
          const isLast = index === stages.length - 1;

          return (
            <div key={index} className="relative">
              {/* Connecting Line */}
              {!isLast && (
                <div
                  className={`absolute left-5 top-10 w-0.5 h-12 transition-colors ${
                    status === 'completed'
                      ? 'bg-green-500'
                      : darkMode
                      ? 'bg-slate-600'
                      : 'bg-gray-300'
                  }`}
                />
              )}

              {/* Stage Item */}
              <div className="flex items-start space-x-4 pb-8">
                {/* Icon Circle */}
                <div
                  className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center transition-all ${
                    status === 'completed'
                      ? 'bg-green-500 text-white'
                      : status === 'active'
                      ? darkMode
                        ? 'bg-blue-600 text-white animate-pulse'
                        : 'bg-blue-500 text-white animate-pulse'
                      : darkMode
                      ? 'bg-slate-700 text-gray-400'
                      : 'bg-gray-200 text-gray-400'
                  }`}
                >
                  {status === 'completed' ? (
                    <FiCheck size={20} />
                  ) : status === 'active' ? (
                    <FiLoader size={20} className="animate-spin" />
                  ) : (
                    <span className="text-sm font-medium">{index + 1}</span>
                  )}
                </div>

                {/* Stage Info */}
                <div className="flex-1 pt-1">
                  <h4
                    className={`text-sm font-medium ${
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
                  <p
                    className={`text-xs mt-1 ${
                      status === 'active'
                        ? darkMode
                          ? 'text-gray-400'
                          : 'text-gray-600'
                        : darkMode
                        ? 'text-gray-600'
                        : 'text-gray-400'
                    }`}
                  >
                    {stage.description}
                  </p>

                  {/* Show output files for completed stages */}
                  {status === 'completed' && stage.output && (
                    <div className={`mt-2 text-xs ${darkMode ? 'text-gray-500' : 'text-gray-500'}`}>
                      <span className="font-medium">Output: </span>
                      {stage.output}
                    </div>
                  )}

                  {/* Show duration for completed stages */}
                  {status === 'completed' && stage.duration && (
                    <div className={`mt-1 text-xs ${darkMode ? 'text-gray-600' : 'text-gray-400'}`}>
                      Completed in {stage.duration}
                    </div>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default WorkflowStages;
