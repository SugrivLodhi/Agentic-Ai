import Navbar from './Navbar';

export default function Layout({ children }) {
  return (
    <div className="min-h-screen flex flex-col">
      <div className="fixed inset-0 bg-hero-glow pointer-events-none" />
      <Navbar />
      <main className="flex-1 relative">{children}</main>
      <footer className="border-t border-surface-border py-8 mt-12">
        <div className="max-w-7xl mx-auto px-4 text-center text-gray-500 text-sm">
          <p>SoundForge AI — Demo AI-powered musical instrument store</p>
          <p className="mt-1">Built with React, FastAPI, Qdrant & LangChain</p>
        </div>
      </footer>
    </div>
  );
}
