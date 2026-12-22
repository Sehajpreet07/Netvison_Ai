import React from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight } from 'lucide-react';

const COLORS = ['#2f5fd0', '#1f9d6b', '#c98a12', '#8b5cf6', '#e5484d'];

function Initials({ name, color, size = 64 }) {
  const ini = name.split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase();
  return (
    <span className="inline-flex items-center justify-center rounded-2xl font-display font-bold shrink-0" style={{ width: size, height: size, background: `${color}18`, color, border: `1.5px solid ${color}`, fontSize: size * 0.34 }}>
      {ini}
    </span>
  );
}

export default function About() {
  const teamMembers = [
    {
      name: "Sehajpreet Singh",
      role: "Project Lead",
      description: "Spearheads the project vision, coordinates team efforts, and ensures the successful integration of all system components.",
    },
    {
      name: "Kunal Goyal",
      role: "Frontend Developer",
      description: "Architects the user interface and crafts a seamless, intuitive, and highly responsive user experience using React.",
    },
    {
      name: "Akshat",
      role: "Machine Learning Engineer",
      description: "Handles model training, testing, and validation, ensuring our deep learning architecture achieves maximum accuracy.",
    },
    {
      name: "Abhishek Chauhan",
      role: "Backend Developer",
      description: "Develops the robust API infrastructure and data pipelines that power real-time intrusion detection and processing.",
    },
    {
      name: "Gurkirit Singh",
      role: "QA & Systems Tester",
      description: "Acts as the dedicated user tester, rigorously evaluating the entire system to ensure flawless operation and reliability.",
    }
  ];
  const [lead, ...rest] = teamMembers;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 w-full">
      <div className="grid grid-cols-1 lg:grid-cols-[1fr_1.2fr] gap-12 mb-14 items-end">
        <h1 className="font-display text-4xl md:text-5xl font-bold leading-tight">About our team</h1>
        <p className="text-muted text-lg leading-relaxed">
          We are a dedicated group of second-year computer engineering students at <strong className="text-fg">Amity University Punjab</strong>.
          Driven by a shared passion to innovate and create something truly impactful, we have combined our unique skills
          in deep learning, software development, and quality assurance to build this network intrusion detection system
          for our 2026 capstone project.
        </p>
      </div>

      {/* Lead */}
      <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5 }} className="panel-ink p-8 md:p-10 flex flex-col md:flex-row gap-8 md:items-center mb-8">
        <Initials name={lead.name} color={COLORS[0]} size={96} />
        <div className="relative">
          <p className="text-chan-b font-medium mb-1">{lead.role}</p>
          <h2 className="font-display text-3xl font-bold mb-3">{lead.name}</h2>
          <p className="text-muted leading-relaxed max-w-2xl">{lead.description}</p>
        </div>
      </motion.div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        {rest.map((member, i) => (
          <motion.div key={member.name} initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5, delay: 0.15 + i * 0.08 }} className="panel p-6">
            <Initials name={member.name} color={COLORS[i + 1]} />
            <h3 className="font-display text-lg font-bold mt-5">{member.name}</h3>
            <p className="text-sm font-medium mt-1 mb-3" style={{ color: COLORS[i + 1] }}>{member.role}</p>
            <p className="text-sm text-muted leading-relaxed">{member.description}</p>
          </motion.div>
        ))}
      </div>

      <div className="flex justify-center mt-14">
        <Link to="/home" className="btn-primary text-base px-9 py-3.5 group">
          <span>Launch detection platform</span>
          <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
        </Link>
      </div>
    </div>
  );
}
