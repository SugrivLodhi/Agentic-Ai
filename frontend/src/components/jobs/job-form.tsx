'use client';

import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { Plus, X, ChevronRight, ChevronLeft } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { JOB_TYPE_OPTIONS } from '@/lib/constants';
import type { CreateJobRequest } from '@/types';

const step1Schema = z.object({
  title: z.string().min(3, 'Title must be at least 3 characters'),
  department: z.string().optional(),
  job_type: z.enum(['full_time', 'part_time', 'contract', 'internship', 'remote']),
  location: z.string().optional(),
});

const step2Schema = z.object({
  description: z.string().min(50, 'Description must be at least 50 characters'),
  requirements: z.string().optional(),
});

const step3Schema = z.object({
  required_experience_years: z.coerce.number().min(0).max(30).optional(),
  salary_min: z.coerce.number().min(0).optional(),
  salary_max: z.coerce.number().min(0).optional(),
});

const fullSchema = step1Schema.merge(step2Schema).merge(step3Schema);
type FormValues = z.infer<typeof fullSchema>;

interface JobFormProps {
  defaultValues?: Partial<FormValues>;
  onSubmit: (data: CreateJobRequest & { required_skills: string[] }) => void;
  isSubmitting?: boolean;
}

const STEPS = ['Basic Info', 'Description', 'Details'];

export function JobForm({ defaultValues, onSubmit, isSubmitting }: JobFormProps) {
  const [step, setStep] = useState(0);
  const [skills, setSkills] = useState<string[]>(defaultValues ? [] : []);
  const [skillInput, setSkillInput] = useState('');

  const {
    register,
    handleSubmit,
    setValue,
    watch,
    trigger,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(fullSchema),
    defaultValues: {
      job_type: 'full_time',
      ...defaultValues,
    },
  });

  const addSkill = () => {
    const trimmed = skillInput.trim();
    if (trimmed && !skills.includes(trimmed)) {
      setSkills((prev) => [...prev, trimmed]);
    }
    setSkillInput('');
  };

  const removeSkill = (skill: string) => {
    setSkills((prev) => prev.filter((s) => s !== skill));
  };

  const handleNext = async () => {
    const fieldsToValidate: (keyof FormValues)[] =
      step === 0
        ? ['title', 'job_type']
        : step === 1
          ? ['description']
          : [];
    const valid = await trigger(fieldsToValidate);
    if (valid) setStep((s) => s + 1);
  };

  const handleFormSubmit = handleSubmit((data) => {
    onSubmit({ ...data, required_skills: skills });
  });

  return (
    <div className="space-y-6">
      {/* Step Indicator */}
      <div className="flex items-center gap-2">
        {STEPS.map((s, i) => (
          <React.Fragment key={s}>
            <div
              className={`flex items-center gap-2 ${i <= step ? 'text-primary' : 'text-muted-foreground'}`}
            >
              <div
                className={`flex h-7 w-7 items-center justify-center rounded-full text-xs font-medium ${
                  i < step
                    ? 'bg-primary text-primary-foreground'
                    : i === step
                      ? 'border-2 border-primary text-primary'
                      : 'border border-muted-foreground'
                }`}
              >
                {i < step ? '✓' : i + 1}
              </div>
              <span className="text-sm font-medium hidden sm:inline">{s}</span>
            </div>
            {i < STEPS.length - 1 && (
              <div className={`flex-1 h-px ${i < step ? 'bg-primary' : 'bg-border'}`} />
            )}
          </React.Fragment>
        ))}
      </div>

      <form onSubmit={handleFormSubmit} className="space-y-5">
        {step === 0 && (
          <>
            <div className="space-y-2">
              <Label htmlFor="title">Job Title *</Label>
              <Input id="title" placeholder="e.g. Senior Backend Engineer" {...register('title')} />
              {errors.title && <p className="text-sm text-destructive">{errors.title.message}</p>}
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="job_type">Job Type *</Label>
                <Select
                  defaultValue={defaultValues?.job_type ?? 'full_time'}
                  onValueChange={(v) => setValue('job_type', v as FormValues['job_type'])}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {JOB_TYPE_OPTIONS.map((o) => (
                      <SelectItem key={o.value} value={o.value}>
                        {o.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-2">
                <Label htmlFor="department">Department</Label>
                <Input id="department" placeholder="e.g. Engineering" {...register('department')} />
              </div>
            </div>
            <div className="space-y-2">
              <Label htmlFor="location">Location</Label>
              <Input id="location" placeholder="e.g. Remote, New York, NY" {...register('location')} />
            </div>
          </>
        )}

        {step === 1 && (
          <>
            <div className="space-y-2">
              <Label htmlFor="description">Job Description *</Label>
              <Textarea
                id="description"
                rows={8}
                placeholder="Describe the role, responsibilities, and what success looks like..."
                {...register('description')}
              />
              {errors.description && (
                <p className="text-sm text-destructive">{errors.description.message}</p>
              )}
            </div>
            <div className="space-y-2">
              <Label htmlFor="requirements">Requirements</Label>
              <Textarea
                id="requirements"
                rows={5}
                placeholder="List the qualifications, skills, and experience required..."
                {...register('requirements')}
              />
            </div>
            <div className="space-y-2">
              <Label>Required Skills</Label>
              <div className="flex gap-2">
                <Input
                  value={skillInput}
                  onChange={(e) => setSkillInput(e.target.value)}
                  placeholder="Add a skill (e.g. Python, React, AWS)"
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault();
                      addSkill();
                    }
                  }}
                />
                <Button type="button" variant="outline" onClick={addSkill}>
                  <Plus className="h-4 w-4" />
                </Button>
              </div>
              {skills.length > 0 && (
                <div className="flex flex-wrap gap-2 pt-1">
                  {skills.map((skill) => (
                    <span
                      key={skill}
                      className="inline-flex items-center gap-1 rounded-md bg-secondary px-3 py-1 text-sm font-medium"
                    >
                      {skill}
                      <button type="button" onClick={() => removeSkill(skill)}>
                        <X className="h-3 w-3 text-muted-foreground hover:text-foreground" />
                      </button>
                    </span>
                  ))}
                </div>
              )}
            </div>
          </>
        )}

        {step === 2 && (
          <>
            <div className="space-y-2">
              <Label htmlFor="required_experience_years">Required Experience (years)</Label>
              <Input
                id="required_experience_years"
                type="number"
                min={0}
                max={30}
                placeholder="e.g. 3"
                {...register('required_experience_years')}
              />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="salary_min">Salary Min (USD/year)</Label>
                <Input
                  id="salary_min"
                  type="number"
                  placeholder="e.g. 80000"
                  {...register('salary_min')}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="salary_max">Salary Max (USD/year)</Label>
                <Input
                  id="salary_max"
                  type="number"
                  placeholder="e.g. 120000"
                  {...register('salary_max')}
                />
              </div>
            </div>
          </>
        )}

        {/* Navigation */}
        <div className="flex justify-between pt-2">
          <Button
            type="button"
            variant="outline"
            onClick={() => setStep((s) => s - 1)}
            disabled={step === 0}
          >
            <ChevronLeft className="mr-1 h-4 w-4" /> Back
          </Button>
          {step < STEPS.length - 1 ? (
            <Button type="button" onClick={handleNext}>
              Next <ChevronRight className="ml-1 h-4 w-4" />
            </Button>
          ) : (
            <Button type="submit" disabled={isSubmitting}>
              {isSubmitting ? 'Creating...' : 'Create Job'}
            </Button>
          )}
        </div>
      </form>
    </div>
  );
}
