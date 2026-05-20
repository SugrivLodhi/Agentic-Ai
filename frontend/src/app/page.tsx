import React from 'react';
import Link from 'next/link';
import {
  Brain,
  Search,
  FileText,
  Users,
  BarChart3,
  MessageSquare,
  ArrowRight,
  Check,
  Star,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { PLAN_FEATURES } from '@/lib/constants';
import { formatCurrency } from '@/lib/utils';

const features = [
  {
    icon: FileText,
    title: 'AI Resume Parsing',
    description:
      'Automatically extract skills, experience, education, and key information from PDF and DOCX resumes with 95%+ accuracy.',
    color: 'bg-blue-500/10 text-blue-600 dark:text-blue-400',
  },
  {
    icon: BarChart3,
    title: 'Intelligent Candidate Ranking',
    description:
      'Score candidates on a 0-100 scale based on skill match, experience, education, and semantic relevance to the job.',
    color: 'bg-green-500/10 text-green-600 dark:text-green-400',
  },
  {
    icon: Search,
    title: 'Semantic AI Search',
    description:
      'Find the perfect candidates using natural language. Just describe who you\'re looking for and our AI does the rest.',
    color: 'bg-purple-500/10 text-purple-600 dark:text-purple-400',
  },
  {
    icon: MessageSquare,
    title: 'RAG-Powered Chat Assistant',
    description:
      'Ask anything about your candidates. "Who has the most experience with React?" — get intelligent answers instantly.',
    color: 'bg-orange-500/10 text-orange-600 dark:text-orange-400',
  },
  {
    icon: Users,
    title: 'Team Collaboration',
    description:
      'Invite recruiters, share candidate pipelines, assign roles, and collaborate in real-time across your organization.',
    color: 'bg-pink-500/10 text-pink-600 dark:text-pink-400',
  },
  {
    icon: Brain,
    title: 'AI Interview Questions',
    description:
      'Generate tailored interview questions for each candidate based on their profile, skills, and the job requirements.',
    color: 'bg-indigo-500/10 text-indigo-600 dark:text-indigo-400',
  },
];

const testimonials = [
  {
    name: 'Sarah Chen',
    title: 'Head of Talent, TechCorp',
    avatar: 'SC',
    quote: 'RecruiterAI cut our screening time by 80%. The AI ranking is incredibly accurate.',
  },
  {
    name: 'Marcus Johnson',
    title: 'Recruiting Lead, StartupXYZ',
    avatar: 'MJ',
    quote: "The semantic search feature alone is worth the price. It's like magic.",
  },
  {
    name: 'Priya Patel',
    title: 'HR Director, Enterprise Co',
    avatar: 'PP',
    quote: 'Finally, an AI recruiting tool that actually understands context and nuance.',
  },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-background">
      {/* Nav */}
      <nav className="sticky top-0 z-50 border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="container flex h-16 items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary text-primary-foreground">
              <Brain className="h-4 w-4" />
            </div>
            <span className="font-bold text-lg">RecruiterAI</span>
          </div>
          <div className="hidden md:flex items-center gap-6 text-sm">
            <a href="#features" className="text-muted-foreground hover:text-foreground transition-colors">Features</a>
            <a href="#pricing" className="text-muted-foreground hover:text-foreground transition-colors">Pricing</a>
          </div>
          <div className="flex items-center gap-3">
            <Button variant="ghost" asChild>
              <Link href="/auth/login">Log in</Link>
            </Button>
            <Button asChild>
              <Link href="/auth/register">Get Started Free</Link>
            </Button>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="relative overflow-hidden py-24 md:py-32">
        <div className="absolute inset-0 -z-10 bg-gradient-to-br from-primary/5 via-background to-purple-500/5" />
        <div className="absolute top-20 left-1/2 -translate-x-1/2 w-[600px] h-[600px] rounded-full bg-primary/10 blur-3xl -z-10" />
        <div className="container text-center">
          <Badge variant="secondary" className="mb-6">
            🚀 AI-Powered Recruitment Platform
          </Badge>
          <h1 className="text-4xl md:text-6xl font-bold tracking-tight mb-6 leading-tight">
            Screen Candidates{' '}
            <span className="bg-gradient-to-r from-primary to-purple-600 bg-clip-text text-transparent">
              10x Faster
            </span>{' '}
            with AI
          </h1>
          <p className="text-xl text-muted-foreground mb-10 max-w-2xl mx-auto">
            Parse resumes, rank candidates, and find the perfect hire using semantic search and
            AI-powered analysis — all in one platform built for modern recruiting teams.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button size="lg" asChild className="gap-2">
              <Link href="/auth/register">
                Start Free Today <ArrowRight className="h-4 w-4" />
              </Link>
            </Button>
            <Button size="lg" variant="outline" asChild>
              <Link href="/auth/login">View Demo</Link>
            </Button>
          </div>
          <div className="mt-10 flex items-center justify-center gap-8 text-sm text-muted-foreground">
            <div className="flex items-center gap-1.5">
              <Check className="h-4 w-4 text-green-500" />
              No credit card required
            </div>
            <div className="flex items-center gap-1.5">
              <Check className="h-4 w-4 text-green-500" />
              Free plan available
            </div>
            <div className="flex items-center gap-1.5">
              <Check className="h-4 w-4 text-green-500" />
              Setup in 5 minutes
            </div>
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="py-24 bg-muted/30">
        <div className="container">
          <div className="text-center mb-16">
            <Badge variant="secondary" className="mb-4">Features</Badge>
            <h2 className="text-3xl md:text-4xl font-bold mb-4">
              Everything you need to hire smarter
            </h2>
            <p className="text-muted-foreground text-lg max-w-xl mx-auto">
              Powered by state-of-the-art LLMs and vector search technology
            </p>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((feature) => {
              const Icon = feature.icon;
              return (
                <Card key={feature.title} className="border-0 shadow-sm hover:shadow-md transition-shadow">
                  <CardHeader>
                    <div className={`flex h-12 w-12 items-center justify-center rounded-xl mb-4 ${feature.color}`}>
                      <Icon className="h-6 w-6" />
                    </div>
                    <CardTitle className="text-lg">{feature.title}</CardTitle>
                    <CardDescription className="leading-relaxed">{feature.description}</CardDescription>
                  </CardHeader>
                </Card>
              );
            })}
          </div>
        </div>
      </section>

      {/* Pricing */}
      <section id="pricing" className="py-24">
        <div className="container">
          <div className="text-center mb-16">
            <Badge variant="secondary" className="mb-4">Pricing</Badge>
            <h2 className="text-3xl md:text-4xl font-bold mb-4">
              Simple, transparent pricing
            </h2>
            <p className="text-muted-foreground text-lg">Start free, scale as you grow</p>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 items-start">
            {(Object.entries(PLAN_FEATURES) as [string, typeof PLAN_FEATURES['free']][]).map(([key, plan]) => (
              <Card
                key={key}
                className={key === 'pro' ? 'border-primary shadow-lg relative' : ''}
              >
                {key === 'pro' && (
                  <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                    <Badge className="gap-1">
                      <Star className="h-3 w-3" /> Most Popular
                    </Badge>
                  </div>
                )}
                <CardHeader className="pb-4">
                  <CardTitle className="text-xl">{plan.name}</CardTitle>
                  <div className="mt-2">
                    {plan.price === 0 && key !== 'enterprise' ? (
                      <span className="text-3xl font-bold">Free</span>
                    ) : key === 'enterprise' ? (
                      <span className="text-3xl font-bold">Custom</span>
                    ) : (
                      <>
                        <span className="text-3xl font-bold">{formatCurrency(plan.price)}</span>
                        <span className="text-muted-foreground text-sm">/mo</span>
                      </>
                    )}
                  </div>
                </CardHeader>
                <CardContent>
                  <ul className="space-y-2.5 mb-6">
                    {plan.features.map((f) => (
                      <li key={f} className="flex items-start gap-2 text-sm">
                        <Check className="h-4 w-4 text-green-500 shrink-0 mt-0.5" />
                        {f}
                      </li>
                    ))}
                  </ul>
                  <Button
                    className="w-full"
                    variant={key === 'pro' ? 'default' : 'outline'}
                    asChild
                  >
                    <Link href={key === 'enterprise' ? '/contact' : '/auth/register'}>
                      {key === 'enterprise' ? 'Contact Sales' : 'Get Started'}
                    </Link>
                  </Button>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Testimonials */}
      <section className="py-24 bg-muted/30">
        <div className="container">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold mb-4">Loved by recruiting teams</h2>
          </div>
          <div className="grid md:grid-cols-3 gap-6">
            {testimonials.map((t) => (
              <Card key={t.name}>
                <CardContent className="pt-6">
                  <div className="flex gap-1 mb-4">
                    {Array.from({ length: 5 }).map((_, i) => (
                      <Star key={i} className="h-4 w-4 fill-yellow-400 text-yellow-400" />
                    ))}
                  </div>
                  <p className="text-sm leading-relaxed mb-6 text-muted-foreground">&quot;{t.quote}&quot;</p>
                  <div className="flex items-center gap-3">
                    <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary/10 text-primary font-semibold text-sm">
                      {t.avatar}
                    </div>
                    <div>
                      <p className="font-medium text-sm">{t.name}</p>
                      <p className="text-xs text-muted-foreground">{t.title}</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-24">
        <div className="container">
          <div className="relative rounded-2xl bg-primary px-8 py-16 text-center text-primary-foreground overflow-hidden">
            <div className="absolute inset-0 bg-gradient-to-br from-primary to-purple-700 opacity-90" />
            <div className="relative">
              <h2 className="text-3xl md:text-4xl font-bold mb-4">
                Ready to transform your hiring?
              </h2>
              <p className="text-primary-foreground/80 text-lg mb-8 max-w-xl mx-auto">
                Join thousands of recruiting teams using AI to find the best candidates faster.
              </p>
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Button size="lg" variant="secondary" asChild>
                  <Link href="/auth/register">Start Free — No Credit Card</Link>
                </Button>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t py-12 bg-muted/30">
        <div className="container flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <div className="flex h-6 w-6 items-center justify-center rounded-md bg-primary text-primary-foreground">
              <Brain className="h-3 w-3" />
            </div>
            <span className="font-semibold">RecruiterAI</span>
          </div>
          <p className="text-sm text-muted-foreground">
            © {new Date().getFullYear()} RecruiterAI. All rights reserved.
          </p>
        </div>
      </footer>
    </div>
  );
}
