import React, { useState } from 'react';
import axios from 'axios';

const FileUpload = ({ onUploadSuccess }) => {
    const [uploading, setUploading] = useState(false);
    const [error, setError] = useState(null);
    const [dragActive, setDragActive] = useState(false);

    const handleDrag = (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === "dragenter" || e.type === "dragover") {
            setDragActive(true);
        } else if (e.type === "dragleave") {
            setDragActive(false);
        }
    };

    const handleDrop = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);
        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            processFile(e.dataTransfer.files[0]);
        }
    };

    const handleFileChange = (e) => {
        const file = e.target.files[0];
        if (file) processFile(file);
    };

    const processFile = async (file) => {
        if (file.size > 10 * 1024 * 1024) {
            setError('File too large (Max 10MB)');
            return;
        }

        const validTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
        // Note: MIME type checking in browser is sometimes unreliable, so we also check extension
        const validExtensions = ['pdf', 'docx'];
        const extension = file.name.split('.').pop().toLowerCase();

        if (!validTypes.includes(file.type) && !validExtensions.includes(extension)) {
            setError('Invalid file type. Please upload PDF or DOCX.');
            return;
        }

        setUploading(true);
        setError(null);

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await axios.post('http://localhost:8000/api/resumes/upload', formData, {
                headers: { 'Content-Type': 'multipart/form-data' },
            });
            // Simulate a small delay for better UX if it's too fast
            setTimeout(() => {
                onUploadSuccess(response.data);
            }, 800);
        } catch (err) {
            console.error(err);
            const errorMsg = err.response?.data?.detail || 'Upload failed. Please try again.';
            setError(errorMsg);
            setUploading(false);
        }
    };

    return (
        <div className="w-full h-full p-6 sm:p-10">
            <div
                className={`
                    relative group flex flex-col items-center justify-center w-full h-80 sm:h-96
                    rounded-3xl border-3 border-dashed transition-all duration-300 ease-in-out cursor-pointer overflow-hidden
                    ${dragActive
                        ? 'border-blue-500 bg-blue-50/70 scale-[1.01] shadow-2xl shadow-blue-500/20'
                        : 'border-gray-200 bg-gray-50/30 hover:bg-white hover:border-blue-400 hover:shadow-xl hover:shadow-blue-500/10'
                    }
                    ${uploading ? 'pointer-events-none border-transparent bg-transparent' : ''}
                `}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
            >
                <input
                    type="file"
                    accept=".pdf,.docx"
                    onChange={handleFileChange}
                    disabled={uploading}
                    className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-20"
                />

                {uploading ? (
                    <div className="flex flex-col items-center justify-center space-y-6 z-10">
                        <div className="relative w-24 h-24">
                            <div className="absolute inset-0 border-4 border-gray-200 rounded-full"></div>
                            <div className="absolute inset-0 border-4 border-blue-600 rounded-full border-t-transparent animate-spin"></div>
                            <div className="absolute inset-0 flex items-center justify-center font-bold text-blue-600 text-sm animate-pulse">
                                AI
                            </div>
                        </div>
                        <div className="text-center space-y-2">
                            <h3 className="text-xl font-bold text-gray-800">Analyzing Resume...</h3>
                            <p className="text-gray-500 text-sm">Extracting skills, experience, and contact info</p>
                        </div>
                    </div>
                ) : (
                    <div className="flex flex-col items-center justify-center space-y-6 pointer-events-none transition-transform duration-300 group-hover:scale-105">

                        {/* Icon Container */}
                        <div className={`
                            w-24 h-24 rounded-full bg-blue-50 flex items-center justify-center mb-2 shadow-inner
                            group-hover:bg-blue-100/80 transition-colors duration-300 relative
                        `}>
                            <div className="absolute inset-0 rounded-full bg-blue-400/20 blur-xl opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
                            <span className="text-5xl drop-shadow-sm transform group-hover:-translate-y-1 transition-transform duration-300">📄</span>

                            {/* Decorative badge */}
                            <div className="absolute -right-2 -top-2 bg-gradient-to-br from-green-400 to-emerald-600 text-white text-[10px] font-bold px-2 py-1 rounded-full shadow-lg border border-white">
                                DOCX / PDF
                            </div>
                        </div>

                        <div className="text-center space-y-2 max-w-sm">
                            <p className="text-xl sm:text-2xl font-bold text-gray-700 group-hover:text-gray-900 transition-colors">
                                Drop your resume here
                            </p>
                            <p className="text-gray-500 font-medium group-hover:text-blue-600 transition-colors">
                                or click to browse files
                            </p>
                        </div>

                        <div className="flex items-center gap-3 pt-4 opacity-60 group-hover:opacity-100 transition-opacity duration-300">
                            <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white border border-gray-200 text-xs font-semibold text-gray-500 shadow-sm">
                                <span className="w-2 h-2 rounded-full bg-red-500"></span> PDF
                            </div>
                            <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white border border-gray-200 text-xs font-semibold text-gray-500 shadow-sm">
                                <span className="w-2 h-2 rounded-full bg-blue-500"></span> DOCX
                            </div>
                        </div>
                    </div>
                )}
            </div>

            {error && (
                <div className="mt-6 mx-auto max-w-md p-4 bg-red-50 border border-red-100 rounded-xl flex items-center gap-3 shadow-sm animate-fade-in-up">
                    <div className="w-8 h-8 rounded-full bg-red-100 text-red-500 flex items-center justify-center shrink-0">
                        ⚠️
                    </div>
                    <p className="text-red-700 text-sm font-medium">{error}</p>
                    <button onClick={() => setError(null)} className="ml-auto text-red-400 hover:text-red-600">
                        ✕
                    </button>
                </div>
            )}
        </div>
    );
};

export default FileUpload;
