"use client";
import { Shell } from '@/components/layout/Shell';

export default function SettingsPage() {
  return (
    <Shell>
      <div className="max-w-4xl mx-auto space-y-8">
        <h1 className="text-3xl font-black">Workspace settings</h1>
        <section className="glass rounded-3xl p-8 space-y-4">
          <h2 className="text-xl font-bold">Outbound delivery disabled</h2>
          <p className="text-white/60">Only fictional, local draft previews are supported. Provider credentials, real contact collection, SMTP and live outreach cannot be configured in this release.</p>
          <p className="text-white/40">Account profile editing is not implemented. No settings have been changed.</p>
        </section>
      </div>
    </Shell>
  );
}
