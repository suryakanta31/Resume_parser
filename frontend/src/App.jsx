import React, { useState } from 'react';
import FileUpload from './components/FileUpload';
import ParsingResults from './components/ParsingResults';
import RecruiterSearch from './components/RecruiterSearch';

function App() {
  const [parsedData, setParsedData] = useState(null);
  const [view, setView] = useState('parser'); // 'parser' or 'recruiter'

  const handleUploadSuccess = (data) => {
    setParsedData(data);
  };

  return (
    <div className="min-h-screen bg-slate-50 relative selection:bg-blue-100 selection:text-blue-900 font-sans overflow-x-hidden">

      {/* Background Gradients */}
      <div className="fixed inset-0 -z-10 h-full w-full bg-slate-50">
        <div className="absolute top-0 right-0 -mr-20 -mt-20 h-[500px] w-[500px] rounded-full bg-gradient-to-br from-blue-100 to-indigo-100 blur-[100px] opacity-70 animate-pulse-slow"></div>
        <div className="absolute bottom-0 left-0 -ml-20 -mb-20 h-[500px] w-[500px] rounded-full bg-gradient-to-tr from-purple-100 to-pink-100 blur-[100px] opacity-70 animate-pulse-slow" style={{ animationDelay: '2s' }}></div>
      </div>

      {/* Navbar */}
      <nav className="fixed top-0 w-full z-50 backdrop-blur-md bg-white/70 border-b border-white/50 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-2 group cursor-pointer" onClick={() => setView('parser')}>
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-600 to-indigo-600 flex items-center justify-center text-white font-bold text-lg shadow-lg group-hover:shadow-blue-500/30 transition-all duration-300">
                P
              </div>
              <span className="font-display font-bold text-xl text-gray-800 tracking-tight group-hover:text-blue-600 transition-colors">
                Resume<span className="text-blue-600">Parser</span>
              </span>
            </div>

            <div className="flex items-center gap-4">
              {/* View Switcher */}
              <div className="bg-gray-100 p-1 rounded-lg flex items-center">
                <button
                  onClick={() => setView('parser')}
                  className={`px-3 py-1.5 rounded-md text-sm font-semibold transition-all ${view === 'parser' ? 'bg-white text-blue-600 shadow-sm' : 'text-gray-500 hover:text-gray-800'
                    }`}
                >
                  Parser
                </button>
                <button
                  onClick={() => setView('recruiter')}
                  className={`px-3 py-1.5 rounded-md text-sm font-semibold transition-all ${view === 'recruiter' ? 'bg-white text-blue-600 shadow-sm' : 'text-gray-500 hover:text-gray-800'
                    }`}
                >
                  Recruiter
                </button>
              </div>

              <a href="#" className="hidden md:block text-sm font-medium text-gray-500 hover:text-gray-900 transition-colors">Docs</a>
              <button className="text-sm font-medium text-white bg-gray-900 hover:bg-gray-800 px-4 py-2 rounded-lg transition-all shadow-lg hover:shadow-xl transform hover:-translate-y-0.5">
                Github
              </button>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="pt-24 pb-12 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto min-h-[calc(100vh-80px)] flex flex-col items-center">

        {view === 'parser' ? (
          <>
            {/* Intro Text (Only show when not parsing results to keep focus clean) */}
            {!parsedData && (
              <div className="text-center mb-12 max-w-2xl mx-auto animate-fade-in-up">
                <h1 className="text-4xl sm:text-5xl md:text-6xl font-bold font-display text-gray-900 mb-6 leading-tight">
                  Transform Resumes into <br />
                  <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-indigo-600">Structured Data</span>
                </h1>
                <p className="text-lg text-gray-600 mb-8 leading-relaxed">
                  Our AI-powered engine extracts key information from PDF and DOCX resumes instantly.
                  Get structured JSON output with 98% accuracy.
                </p>
              </div>
            )}

            {/* Card Container */}
            <div className={`
                w-full transition-all duration-700 ease-in-out
                ${parsedData ? 'max-w-6xl' : 'max-w-2xl'}
                `}>
              <div className="relative bg-white/80 backdrop-blur-xl rounded-3xl border border-white/60 shadow-[0_8px_30px_rgb(0,0,0,0.04)] overflow-hidden">

                {/* Back Button (Only visible on Results) */}
                {parsedData && (
                  <div className="absolute top-6 right-6 z-10">
                    <button
                      onClick={() => setParsedData(null)}
                      className="bg-white hover:bg-gray-50 text-gray-600 px-4 py-2 rounded-xl border border-gray-200 shadow-sm text-sm font-semibold transition-all hover:shadow-md flex items-center gap-2"
                    >
                      <span>←</span> Process Another
                    </button>
                  </div>
                )}

                {parsedData ? (
                  <ParsingResults data={parsedData} />
                ) : (
                  <div className="p-2">
                    <FileUpload onUploadSuccess={handleUploadSuccess} />
                  </div>
                )}
              </div>
            </div>
          </>
        ) : (
          <RecruiterSearch />
        )}

      </main>

      {/* Footer */}
      {!parsedData && view === 'parser' && (
        <footer className="w-full text-center py-6 text-gray-400 text-sm">
          <p>© 2026 ResumeParser AI. Secure & Private Processing.</p>
        </footer>
      )}

    </div>
  );
}

export default App;
