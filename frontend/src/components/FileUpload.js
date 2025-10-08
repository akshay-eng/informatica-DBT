import { useState, useCallback } from 'react';
import { FiUploadCloud, FiX } from 'react-icons/fi';

const FileUpload = ({ onFileUpload, darkMode }) => {
  const [isDragging, setIsDragging] = useState(false);

  const handleDragEnter = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  }, []);

  const handleDragOver = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
  }, []);

  const handleDrop = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    const files = Array.from(e.dataTransfer.files).filter(
      file => file.name.endsWith('.xml')
    );

    if (files.length > 0) {
      onFileUpload(files);
    }
  }, [onFileUpload]);

  const handleFileInput = (e) => {
    const files = Array.from(e.target.files).filter(
      file => file.name.endsWith('.xml')
    );

    if (files.length > 0) {
      onFileUpload(files);
    }
    e.target.value = '';
  };

  return (
    <div
      onDragEnter={handleDragEnter}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      className={`relative border-2 border-dashed rounded-xl p-8 transition-all cursor-pointer ${
        isDragging
          ? darkMode
            ? 'border-blue-500 bg-blue-500/10 scale-105'
            : 'border-blue-500 bg-blue-50 scale-105'
          : darkMode
            ? 'border-slate-600 hover:border-slate-500 bg-slate-700/30'
            : 'border-gray-300 hover:border-gray-400 bg-gray-50'
      }`}
    >
      <input
        type="file"
        multiple
        accept=".xml"
        onChange={handleFileInput}
        className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
        id="file-upload"
      />

      <div className="text-center space-y-4">
        <div className={`mx-auto w-16 h-16 rounded-full flex items-center justify-center transition-all ${
          isDragging
            ? 'bg-blue-500 scale-110'
            : darkMode
              ? 'bg-slate-600'
              : 'bg-gray-200'
        }`}>
          <FiUploadCloud
            size={32}
            className={isDragging ? 'text-white' : darkMode ? 'text-gray-300' : 'text-gray-600'}
          />
        </div>

        <div>
          <p className={`text-lg font-medium ${darkMode ? 'text-gray-200' : 'text-gray-700'}`}>
            {isDragging ? 'Drop files here' : 'Drag & drop XML files'}
          </p>
          <p className={`text-sm mt-1 ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>
            or click to browse
          </p>
        </div>

        <div className={`inline-flex items-center px-4 py-2 rounded-lg text-sm ${
          darkMode ? 'bg-slate-600 text-gray-300' : 'bg-gray-200 text-gray-600'
        }`}>
          <span>Supported: .xml files only</span>
        </div>
      </div>
    </div>
  );
};

export default FileUpload;
