import React, { useState } from 'react';
import Dashboard from './components/Dashboard';
import './App.css';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import AboutProject from './components/AboutProject';
function App() {
  const [darkMode, setDarkMode] = useState(true);

  return (
    <Router>
      <Routes>
        <Route path="/" element={<Dashboard darkMode={darkMode} setDarkMode={setDarkMode} />} />
        <Route path="/about" element={<AboutProject darkMode={darkMode} />} />
      </Routes>
    </Router>
  );
}

export default App;
