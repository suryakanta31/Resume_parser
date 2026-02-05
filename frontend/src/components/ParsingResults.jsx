import React, { useState } from 'react';
import axios from 'axios';

const ParsingResults = ({ data }) => {
    if (!data || !data.data) return null;

    const [isEditing, setIsEditing] = useState(false);
    const [formData, setFormData] = useState(data.data);
    const [saving, setSaving] = useState(false);

    const handleChange = (section, field, value) => {
        setFormData(prev => ({
            ...prev,
            [section]: {
                ...prev[section],
                [field]: value
            }
        }));
    };

    // Helper for nested updates (e.g. location.city)
    const handleNestedChange = (section, parentField, childField, value) => {
        setFormData(prev => ({
            ...prev,
            [section]: {
                ...prev[section],
                [parentField]: {
                    ...prev[section][parentField],
                    [childField]: value
                }
            }
        }));
    };

    const handleSave = async () => {
        setSaving(true);
        try {
            await axios.put(`http://localhost:8000/api/resumes/${data.candidate_id}`, {
                data: formData
            });
            setIsEditing(false);
            alert("Profile saved successfully!");
            window.location.reload();
        } catch (err) {
            console.error(err);
            alert("Failed to save changes.");
        } finally {
            setSaving(false);
        }
    };

    const handleDiscard = async () => {
        if (!window.confirm("Are you sure you want to discard this profile? This cannot be undone.")) return;
        try {
            await axios.delete(`http://localhost:8000/api/resumes/${data.candidate_id}`);
            alert("Profile discarded.");
            window.location.reload();
        } catch (err) {
            console.error(err);
            alert("Failed to discard profile.");
        }
    };

    const { personal_info, professional_info, skills, work_history, education, projects, metadata } = formData;
    const confidencePercent = (metadata.overall_confidence * 100).toFixed(0);

    return (
        <div className="max-w-6xl mx-auto p-4 md:p-8 animate-fade-in-up">

            {/* 1. Centered Header Section */}
            <div className="bg-white rounded-3xl shadow-xl overflow-hidden mb-8 border border-gray-100">
                <div className="bg-gradient-to-r from-blue-600 to-indigo-700 p-8 text-center text-white">
                    <h2 className="text-3xl md:text-4xl font-bold font-display mb-2">Analysis Results</h2>
                    <p className="text-blue-100 mb-6">Review and verify the extracted candidate information</p>

                    <div className="flex justify-center mb-6">
                        <div className="relative w-32 h-32 flex items-center justify-center group cursor-help">
                            <svg className="w-full h-full" viewBox="0 0 36 36">
                                <path
                                    className="text-blue-500/30"
                                    d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                                    fill="none"
                                    stroke="currentColor"
                                    strokeWidth="3"
                                />
                                <path
                                    className={`drop-shadow-lg transition-all duration-1000 ease-out ${Number(confidencePercent) > 80 ? 'text-emerald-400' :
                                        Number(confidencePercent) > 50 ? 'text-yellow-400' : 'text-red-400'
                                        }`}
                                    strokeDasharray={`${confidencePercent}, 100`}
                                    d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                                    fill="none"
                                    stroke="currentColor"
                                    strokeWidth="3"
                                    strokeLinecap="round"
                                />
                            </svg>
                            <div className="absolute inset-0 flex flex-col items-center justify-center">
                                <span className="text-4xl font-bold">{confidencePercent}%</span>
                                <span className="text-xs uppercase tracking-wide opacity-80">Confidence</span>
                            </div>

                            {/* Hover Tooltip for Confidence Factors */}
                            {data.data.confidence_analysis && (
                                <div className="absolute top-full mt-2 w-64 p-4 bg-gray-900 text-white text-xs rounded-xl shadow-2xl opacity-0 group-hover:opacity-100 transition-opacity z-50 pointer-events-none text-left">
                                    <p className="font-bold text-sm mb-1 text-emerald-300">{data.data.confidence_analysis.confidence_level} Confidence</p>
                                    <p className="mb-2 italic opacity-90">{data.data.confidence_analysis.confidence_summary}</p>
                                    <ul className="list-disc pl-4 space-y-1">
                                        {data.data.confidence_analysis.confidence_factors.map((factor, i) => (
                                            <li key={i}>{factor}</li>
                                        ))}
                                    </ul>
                                </div>
                            )}
                        </div>
                    </div>

                    <div className="flex flex-wrap justify-center gap-4">
                        {!isEditing ? (
                            <>
                                <button onClick={() => setIsEditing(true)} className="bg-white/10 hover:bg-white/20 text-white border border-white/30 px-6 py-2 rounded-full font-medium transition-all backdrop-blur-sm">
                                    ✏️ Edit Details
                                </button>
                                <button className="bg-white text-blue-700 hover:bg-blue-50 px-6 py-2 rounded-full font-bold shadow-lg transition-all">
                                    💾 Save / Export
                                </button>
                                <button onClick={handleDiscard} className="bg-red-500/20 hover:bg-red-500/40 text-red-100 border border-red-500/30 px-6 py-2 rounded-full font-medium transition-all backdrop-blur-sm">
                                    🗑️ Discard
                                </button>
                            </>
                        ) : (
                            <>
                                <button onClick={handleSave} disabled={saving} className="bg-emerald-500 hover:bg-emerald-600 text-white px-8 py-2 rounded-full font-bold shadow-lg transition-all">
                                    {saving ? 'Saving...' : '✓ Save Changes'}
                                </button>
                                <button onClick={() => setIsEditing(false)} className="bg-white/10 hover:bg-white/20 text-white border border-white/30 px-6 py-2 rounded-full font-medium transition-all backdrop-blur-sm">
                                    ✕ Cancel
                                </button>
                            </>
                        )}
                    </div>
                </div>
            </div>

            <div className="space-y-8">

                {/* 2. Identity Table */}
                <div className="bg-white rounded-3xl shadow-lg border border-gray-100 overflow-hidden">
                    <div className="p-6 border-b border-gray-100 bg-gray-50/50 flex justify-center">
                        <h3 className="text-xl font-bold text-gray-800 flex items-center gap-2">
                            👤 Identity Information
                        </h3>
                    </div>
                    <div className="p-6 md:p-8">
                        <table className="w-full text-left border-collapse">
                            <tbody>
                                <tr className="border-b border-gray-100 hover:bg-gray-50/50 transition-colors">
                                    <td className="py-4 px-4 w-1/4 text-gray-400 font-bold uppercase text-xs tracking-wider">Full Name</td>
                                    <td className="py-4 px-4 font-semibold text-gray-900 text-lg">
                                        {isEditing ? (
                                            <input className="w-full border p-2 rounded" value={personal_info.full_name || ""} onChange={(e) => handleChange('personal_info', 'full_name', e.target.value)} />
                                        ) : personal_info.full_name || "N/A"}
                                    </td>
                                </tr>
                                <tr className="border-b border-gray-100 hover:bg-gray-50/50 transition-colors">
                                    <td className="py-4 px-4 text-gray-400 font-bold uppercase text-xs tracking-wider">Email Address</td>
                                    <td className="py-4 px-4 text-gray-700 font-medium">
                                        {isEditing ? (
                                            <input className="w-full border p-2 rounded" value={personal_info.email || ""} onChange={(e) => handleChange('personal_info', 'email', e.target.value)} />
                                        ) : personal_info.email || "N/A"}
                                    </td>
                                </tr>
                                <tr className="border-b border-gray-100 hover:bg-gray-50/50 transition-colors">
                                    <td className="py-4 px-4 text-gray-400 font-bold uppercase text-xs tracking-wider">Phone Number</td>
                                    <td className="py-4 px-4 text-gray-700 font-medium">
                                        {isEditing ? (
                                            <input className="w-full border p-2 rounded" value={personal_info.phone || ""} onChange={(e) => handleChange('personal_info', 'phone', e.target.value)} />
                                        ) : personal_info.phone || "N/A"}
                                    </td>
                                </tr>
                                <tr className="hover:bg-gray-50/50 transition-colors">
                                    <td className="py-4 px-4 text-gray-700 font-medium">
                                        {isEditing ? (
                                            <div className="flex gap-2">
                                                <input placeholder="City" className="border p-2 rounded w-1/3" value={personal_info.location?.city || ""} onChange={(e) => handleNestedChange('personal_info', 'location', 'city', e.target.value)} />
                                                <input placeholder="State" className="border p-2 rounded w-1/3" value={personal_info.location?.state || ""} onChange={(e) => handleNestedChange('personal_info', 'location', 'state', e.target.value)} />
                                                <input placeholder="Country" className="border p-2 rounded w-1/3" value={personal_info.location?.country || ""} onChange={(e) => handleNestedChange('personal_info', 'location', 'country', e.target.value)} />
                                            </div>
                                        ) : (
                                            [personal_info.location?.city, personal_info.location?.state, personal_info.location?.country].filter(Boolean).join(", ") || "N/A"
                                        )}
                                    </td>
                                </tr>
                                <tr className="hover:bg-gray-50/50 transition-colors">
                                    <td className="py-4 px-4 text-gray-400 font-bold uppercase text-xs tracking-wider">Online Presence</td>
                                    <td className="py-4 px-4 text-gray-700 font-medium">
                                        {isEditing ? (
                                            <div className="flex flex-col gap-2">
                                                <input placeholder="LinkedIn URL" className="border p-2 rounded" value={personal_info.urls?.linkedin || ""} onChange={(e) => handleNestedChange('personal_info', 'urls', 'linkedin', e.target.value)} />
                                                <input placeholder="GitHub URL" className="border p-2 rounded" value={personal_info.urls?.github || ""} onChange={(e) => handleNestedChange('personal_info', 'urls', 'github', e.target.value)} />
                                                <input placeholder="Portfolio URL" className="border p-2 rounded" value={personal_info.urls?.portfolio || ""} onChange={(e) => handleNestedChange('personal_info', 'urls', 'portfolio', e.target.value)} />
                                            </div>
                                        ) : (
                                            <div className="flex gap-3">
                                                {personal_info.urls?.linkedin && <a href={personal_info.urls.linkedin} target="_blank" rel="noopener noreferrer" className="text-blue-600 hover:underline">LinkedIn</a>}
                                                {personal_info.urls?.github && <a href={personal_info.urls.github} target="_blank" rel="noopener noreferrer" className="text-gray-800 hover:underline">GitHub</a>}
                                                {personal_info.urls?.portfolio && <a href={personal_info.urls.portfolio} target="_blank" rel="noopener noreferrer" className="text-indigo-600 hover:underline">Portfolio</a>}
                                                {!personal_info.urls?.linkedin && !personal_info.urls?.github && !personal_info.urls?.portfolio && <span className="text-gray-400 italic">No links found</span>}
                                            </div>
                                        )}
                                    </td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                </div>

                {/* 3. Professional Summary */}
                <div className="bg-white rounded-3xl shadow-lg border border-gray-100 overflow-hidden text-center p-8">
                    <p className="text-gray-400 font-bold uppercase text-xs tracking-wider mb-2">Current Professional Status</p>
                    <div className="text-3xl font-bold text-gray-800 mb-2">
                        {isEditing ? (
                            <input className="text-center border p-2 rounded" placeholder="Job Title" value={professional_info.current_job_title || ""} onChange={(e) => handleChange('professional_info', 'current_job_title', e.target.value)} />
                        ) : professional_info.current_job_title || "Candidate"}
                    </div>
                    <div className="text-lg text-blue-600 font-medium mb-4">
                        {isEditing ? (
                            <input className="text-center border p-2 rounded" placeholder="Company" value={professional_info.current_company || ""} onChange={(e) => handleChange('professional_info', 'current_company', e.target.value)} />
                        ) : professional_info.current_company || ""}
                    </div>
                    <div className="inline-block bg-gray-100 px-4 py-2 rounded-full text-sm font-semibold text-gray-600">
                        {isEditing ? (
                            <input type="number" className="w-16 bg-transparent text-center border-b border-gray-400 focus:outline-none" value={professional_info.total_experience_years || 0} onChange={(e) => handleChange('professional_info', 'total_experience_years', e.target.value)} />
                        ) : professional_info.total_experience_years} Years of Experience
                    </div>
                </div>

                {/* 4. Skills Grid (Centered) */}
                <div className="bg-white rounded-3xl shadow-lg border border-gray-100 overflow-hidden">
                    <div className="p-6 border-b border-gray-100 bg-gray-50/50 flex justify-center">
                        <h3 className="text-xl font-bold text-gray-800 flex items-center gap-2">
                            ⚡ Detected Skills
                        </h3>
                    </div>
                    <div className="p-8">
                        <div className="flex flex-wrap justify-center gap-3">
                            {skills.map((skill, idx) => (
                                <span key={idx} className={`px-4 py-2 rounded-full border text-sm font-semibold shadow-sm ${skill.proficiency === 'expert' ? 'bg-indigo-50 text-indigo-700 border-indigo-200' :
                                    skill.proficiency === 'advanced' ? 'bg-blue-50 text-blue-700 border-blue-200' :
                                        'bg-white text-gray-700 border-gray-200'
                                    }`}>
                                    {skill.name}
                                </span>
                            ))}
                            {skills.length === 0 && <span className="text-gray-400 italic">No skills extracted</span>}
                        </div>
                    </div>
                </div>

                {/* 5. Work History Table */}
                <div className="bg-white rounded-3xl shadow-lg border border-gray-100 overflow-hidden">
                    <div className="p-6 border-b border-gray-100 bg-gray-50/50 flex justify-center">
                        <h3 className="text-xl font-bold text-gray-800 flex items-center gap-2">
                            💼 Work History
                        </h3>
                    </div>
                    <div className="overflow-x-auto">
                        <table className="w-full text-left">
                            <thead className="bg-gray-50 text-gray-500 text-xs uppercase tracking-wider font-semibold">
                                <tr>
                                    <th className="px-6 py-4">Job Title</th>
                                    <th className="px-6 py-4">Company</th>
                                    <th className="px-6 py-4">Duration</th>
                                    <th className="px-6 py-4">Responsibilities</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-gray-100">
                                {work_history.map((job, idx) => (
                                    <tr key={idx} className="hover:bg-gray-50/50 transition-colors">
                                        <td className="px-6 py-4 font-bold text-gray-800">{job.job_title}</td>
                                        <td className="px-6 py-4 font-medium text-blue-600">{job.company}</td>
                                        <td className="px-6 py-4 text-sm text-gray-500 whitespace-nowrap">
                                            {job.start_date || "?"} - {job.end_date || "Present"}
                                        </td>
                                        <td className="px-6 py-4 text-sm text-gray-600 leading-relaxed max-w-md">
                                            {job.responsibilities}
                                        </td>
                                    </tr>
                                ))}
                                {work_history.length === 0 && (
                                    <tr>
                                        <td colSpan="4" className="px-6 py-8 text-center text-gray-400 italic">No work history found</td>
                                    </tr>
                                )}
                            </tbody>
                        </table>
                    </div>
                </div>

                {/* 6. Education Table */}
                <div className="bg-white rounded-3xl shadow-lg border border-gray-100 overflow-hidden">
                    <div className="p-6 border-b border-gray-100 bg-gray-50/50 flex justify-center">
                        <h3 className="text-xl font-bold text-gray-800 flex items-center gap-2">
                            🎓 Education
                        </h3>
                    </div>
                    <div className="overflow-x-auto">
                        <table className="w-full text-left">
                            <thead className="bg-gray-50 text-gray-500 text-xs uppercase tracking-wider font-semibold">
                                <tr>
                                    <th className="px-6 py-4">Degree</th>
                                    <th className="px-6 py-4">Institution</th>
                                    <th className="px-6 py-4 text-center">Year</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-gray-100">
                                {education.map((edu, idx) => (
                                    <tr key={idx} className="hover:bg-gray-50/50 transition-colors">
                                        <td className="px-6 py-4 font-bold text-gray-800">{edu.degree}</td>
                                        <td className="px-6 py-4 text-gray-600">{edu.institution}</td>
                                        <td className="px-6 py-4 text-center font-medium text-indigo-600">
                                            <span className="bg-indigo-50 px-3 py-1 rounded-full">{edu.year || "N/A"}</span>
                                        </td>
                                    </tr>
                                ))}
                                {education.length === 0 && (
                                    <tr>
                                        <td colSpan="3" className="px-6 py-8 text-center text-gray-400 italic">No education details found</td>
                                    </tr>
                                )}
                            </tbody>
                        </table>
                    </div>
                </div>

                {/* 7. Projects Section */}
                <div className="bg-white rounded-3xl shadow-lg border border-gray-100 overflow-hidden">
                    <div className="p-6 border-b border-gray-100 bg-gray-50/50 flex justify-center">
                        <h3 className="text-xl font-bold text-gray-800 flex items-center gap-2">
                            🚀 Projects
                        </h3>
                    </div>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 p-6">
                        {projects.map((proj, idx) => (
                            <div key={idx} className="border border-gray-200 rounded-xl p-4 hover:shadow-md transition-shadow">
                                <div className="flex justify-between items-start mb-2">
                                    <h4 className="font-bold text-gray-800">{proj.name}</h4>
                                </div>
                                <p className="text-sm text-gray-600 leading-relaxed mb-3">
                                    {proj.description || "No description provided."}
                                </p>
                                {/* Extract links from description if any, simplified for now */}
                                {proj.description && (proj.description.includes("http") || proj.description.includes("github")) && (
                                    <div className="text-xs text-blue-500 overflow-hidden text-ellipsis whitespace-nowrap bg-blue-50 p-2 rounded">
                                        🔗 Link detected in description
                                    </div>
                                )}
                            </div>
                        ))}
                        {projects.length === 0 && (
                            <div className="col-span-2 text-center text-gray-400 italic py-4">No projects detected</div>
                        )}
                    </div>
                </div>

            </div>
        </div>
    );
};

export default ParsingResults;
