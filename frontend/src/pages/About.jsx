import React from 'react';
import { Link } from 'react-router-dom';

export default function About() {
  const teamMembers = [
    {
      name: "Sehajpreet Singh",
      role: "Project Lead",
      description: "Spearheads the project vision, coordinates team efforts, and ensures the successful integration of all system components.",
      image: "https://ui-avatars.com/api/?name=Sehajpreet+Singh&background=007bff&color=fff&size=150"
    },
    {
      name: "Kunal Goyal",
      role: "Frontend Developer",
      description: "Architects the user interface and crafts a seamless, intuitive, and highly responsive user experience using React.",
      image: "https://ui-avatars.com/api/?name=Kunal+Goyal&background=10b981&color=fff&size=150"
    },
    {
      name: "Akshat",
      role: "Machine Learning Engineer",
      description: "Handles model training, testing, and validation, ensuring our deep learning architecture achieves maximum accuracy.",
      image: "https://ui-avatars.com/api/?name=Akshat&background=f59e0b&color=fff&size=150"
    },
    {
      name: "Abhishek Chauhan",
      role: "Backend Developer",
      description: "Develops the robust API infrastructure and data pipelines that power real-time intrusion detection and processing.",
      image: "https://ui-avatars.com/api/?name=Abhishek+Chauhan&background=6366f1&color=fff&size=150"
    },
    {
      name: "Gurkirit Singh",
      role: "QA & Systems Tester",
      description: "Acts as the dedicated user tester, rigorously evaluating the entire system to ensure flawless operation and reliability.",
      image: "https://ui-avatars.com/api/?name=Gurkirit+Singh&background=ef4444&color=fff&size=150"
    }
  ];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 bg-slate-50 min-h-screen">
      <div className="text-center mb-16">
        <h1 className="text-4xl font-bold text-slate-900 mb-4">About Our Team</h1>
        <p className="text-lg text-slate-600 max-w-3xl mx-auto">
          We are a dedicated group of second-year computer engineering students at <strong>Amity University Punjab</strong>. 
          Driven by a shared passion to innovate and create something truly impactful, we have combined our unique skills 
          in deep learning, software development, and quality assurance to build this powerful network intrusion detection system 
          for our 2026 capstone project.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-10">
        {teamMembers.map((member, index) => (
          <div key={index} className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden hover:shadow-md transition-shadow">
            <div className="p-8 text-center">
              <img 
                src={member.image} 
                alt={member.name} 
                className="w-24 h-24 rounded-full mx-auto mb-4 border-4 border-slate-50"
              />
              <h3 className="text-xl font-bold text-slate-800 mb-1">{member.name}</h3>
              <p className="text-blue-600 font-medium text-sm mb-4">{member.role}</p>
              <p className="text-slate-600 text-sm leading-relaxed">
                {member.description}
              </p>
            </div>
          </div>
        ))}
      </div>

      <div className="flex justify-center mt-16">
        <Link 
          to="/home" 
          className="bg-gradient-to-r from-blue-600 to-indigo-600 text-white px-10 py-4 rounded-full font-bold shadow-lg hover:shadow-xl hover:scale-105 transition-all duration-300 flex items-center space-x-3 cursor-pointer"
        >
          <span>Launch Detection Platform</span>
          <span className="text-xl">🚀</span>
        </Link>
      </div>
    </div>
  );
}
