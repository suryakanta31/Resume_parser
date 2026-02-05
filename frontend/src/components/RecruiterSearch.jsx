import React, { useState } from 'react';
import axios from 'axios';

const RecruiterSearch = () => {
    const [skills, setSkills] = useState('');
    const [minExp, setMinExp] = useState('');
    const [maxExp, setMaxExp] = useState('');
    const [candidates, setCandidates] = useState([]);
    const [loading, setLoading] = useState(false);
    const [searched, setSearched] = useState(false);

    const handleSearch = async (e) => {
        e.preventDefault();
        setLoading(true);
        setSearched(true);
        try {
            // Call Spring Boot API
            const response = await axios.get('http://localhost:8080/api/recruiter/search', {
                params: {
                    skills: skills,
                    minExperience: minExp || 0,
                    maxExperience: maxExp || 100
                }
            });
            setCandidates(response.data.content); // Spring Boot returns Page object with 'content'
        } catch (error) {
            console.error("Error searching candidates:", error);
            alert("Failed to connect to Recruiter Service (Spring Boot). Is it running on port 8080?");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="w-full max-w-6xl mx-auto p-6 animate-fade-in-up">
            <div className="bg-white rounded-2xl shadow-xl border border-blue-50 p-8 mb-8">
                <h2 className="text-3xl font-bold font-display text-gray-800 mb-6 flex items-center gap-3">
                    <span className="bg-blue-600 text-white p-2 rounded-lg text-xl">🔍</span>
                    Recruiter Search
                </h2>

                <form onSubmit={handleSearch} className="grid grid-cols-1 md:grid-cols-12 gap-6 items-end">
                    {/* Skills Input */}
                    <div className="md:col-span-6">
                        <label className="block text-sm font-semibold text-gray-700 mb-2">Skills (comma separated)</label>
                        <input
                            type="text"
                            placeholder="e.g. Java, React, Python"
                            value={skills}
                            onChange={(e) => setSkills(e.target.value)}
                            className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 outline-none transition-all placeholder:text-gray-400 font-medium"
                        />
                    </div>

                    {/* Experience Range */}
                    <div className="md:col-span-2">
                        <label className="block text-sm font-semibold text-gray-700 mb-2">Min Exp (Yrs)</label>
                        <input
                            type="number"
                            placeholder="0"
                            value={minExp}
                            onChange={(e) => setMinExp(e.target.value)}
                            className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 outline-none"
                        />
                    </div>
                    <div className="md:col-span-2">
                        <label className="block text-sm font-semibold text-gray-700 mb-2">Max Exp (Yrs)</label>
                        <input
                            type="number"
                            placeholder="10+"
                            value={maxExp}
                            onChange={(e) => setMaxExp(e.target.value)}
                            className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 outline-none"
                        />
                    </div>



                    <div className="md:col-span-2">
                        <button
                            type="submit"
                            disabled={loading}
                            className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 text-white font-bold py-3 px-6 rounded-xl hover:shadow-lg hover:shadow-blue-500/30 transform hover:-translate-y-0.5 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex justify-center items-center"
                        >
                            {loading ? (
                                <span className="animate-spin h-5 w-5 border-2 border-white border-t-transparent rounded-full mr-2"></span>
                            ) : 'Find Talent'}
                        </button>
                    </div>
                </form>
            </div>

            {/* Results Grid */}
            {searched && (
                <div>
                    <h3 className="text-xl font-bold text-gray-800 mb-4 px-2 flex justify-between items-center">
                        <span>Search Results</span>
                        <span className="text-sm font-normal text-gray-500 bg-gray-100 px-3 py-1 rounded-full">{candidates.length} Candidates Found</span>
                    </h3>

                    {candidates.length > 0 ? (
                        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                            {candidates.map((candidate) => (
                                <div key={candidate.id} className="bg-white rounded-xl shadow-sm hover:shadow-md border border-gray-100 p-6 transition-all group">
                                    <div className="flex justify-between items-start mb-4">
                                        <div>
                                            <h4 className="font-bold text-lg text-gray-900 group-hover:text-blue-600 transition-colors">{candidate.fullName}</h4>
                                            <p className="text-sm text-gray-500">{candidate.currentJobTitle || 'Job Title Not Set'}</p>
                                        </div>
                                        <div className="flex gap-2">
                                            {(candidate.resumeQualityScore != null || candidate.parsingConfidence != null) && (
                                                <div className={`text-xs font-bold px-2 py-1 rounded-md ${(candidate.resumeQualityScore || candidate.parsingConfidence * 100) >= 80 ? 'bg-green-100 text-green-700' :
                                                    (candidate.resumeQualityScore || candidate.parsingConfidence * 100) >= 50 ? 'bg-yellow-100 text-yellow-700' :
                                                        'bg-red-100 text-red-700'
                                                    }`}>
                                                    {candidate.resumeQualityScore != null
                                                        ? `${candidate.resumeQualityScore}% Match`
                                                        : `${Math.round(candidate.parsingConfidence * 100)}% Match`
                                                    }
                                                </div>
                                            )}
                                            <div className="bg-blue-50 text-blue-700 font-bold text-xs px-2 py-1 rounded-md">
                                                {candidate.totalExperienceYears} Yrs
                                            </div>
                                        </div>
                                    </div>

                                    <div className="mb-4 space-y-2">
                                        <p className="text-sm text-gray-600 flex items-center gap-2">
                                            <span className="text-gray-400 text-xs">🏢</span> {candidate.currentCompany || 'N/A'}
                                        </p>
                                        <p className="text-sm text-gray-600 flex items-center gap-2">
                                            <span className="text-gray-400 text-xs">📍</span> {candidate.locationCity || 'Remote'}
                                        </p>
                                    </div>

                                    {/* Skills Tags */}
                                    <div className="flex flex-wrap gap-2 mb-4">
                                        {candidate.skills && candidate.skills.slice(0, 4).map((link, idx) => (
                                            <span key={idx} className="bg-gray-100 text-gray-700 text-xs font-medium px-2 py-1 rounded-full border border-gray-200">
                                                {link.skill?.name}
                                            </span>
                                        ))}
                                        {candidate.skills && candidate.skills.length > 4 && (
                                            <span className="text-xs text-gray-400 pt-1">+{candidate.skills.length - 4} more</span>
                                        )}
                                    </div>

                                    <div className="pt-4 border-t border-gray-50 flex justify-between gap-3">
                                        <button className="flex-1 text-sm font-semibold text-gray-700 bg-gray-50 hover:bg-gray-100 py-2 rounded-lg border border-gray-200 transition-colors">
                                            View Profile
                                        </button>
                                        <a
                                            href={`http://localhost:8000/api/resume/download/${candidate.id}`}
                                            target="_blank"
                                            rel="noreferrer"
                                            className="flex-1 text-sm font-semibold text-center text-blue-700 bg-blue-50 hover:bg-blue-100 py-2 rounded-lg border border-blue-100 transition-colors"
                                        >
                                            Resume
                                        </a>
                                    </div>
                                </div>
                            ))}
                        </div>
                    ) : (
                        <div className="text-center py-20 bg-gray-50 rounded-2xl border-2 border-dashed border-gray-200">
                            <p className="text-gray-500 font-medium">No candidates found matching your criteria.</p>
                            <p className="text-sm text-gray-400 mt-2">Try adjusting your skill keywords or experience range.</p>
                        </div>
                    )}
                </div>
            )}
        </div>
    );
};

export default RecruiterSearch;
