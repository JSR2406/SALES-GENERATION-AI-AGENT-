"use client";

import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Zap, 
  Target, 
  Users, 
  MessageSquare,
  ArrowUpRight,
  ArrowDownRight,
  TrendingUp,
  MoreVertical,
  ChevronRight,
  Loader2,
  Send
} from 'lucide-react';
import { Shell } from '@/components/layout/Shell';
import Link from 'next/link';
import { useDashboardStats, useCampaigns } from '@/hooks/useApi';

const Dashboard = () => {
  const { data: statsData, isLoading: statsLoading, error: statsError } = useDashboardStats();
  const { data: campaigns, isLoading: campaignsLoading } = useCampaigns();

  const stats = statsData?.stats ?? [];
  const recentCampaigns = campaigns?.slice(0, 5) ?? [];

  return (
    <Shell>
      <div className="space-y-12"><p className="text-white/40">Dry-run only. New outbound delivery is disabled; no invented activity counts.</p>
        {/* ... (Header and Stats Grid same as before) */}
        
        {/* Main Grid: Activity + Pipeline */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 pb-12">
          <motion.div 
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            className="lg:col-span-2 glass rounded-3xl p-8"
          >
            <div className="flex items-center justify-between mb-8">
              <h2 className="text-xl font-bold">Recent Campaigns</h2>
              <div className="flex items-center gap-2">
                {(statsLoading || campaignsLoading) && <Loader2 className="w-4 h-4 animate-spin text-brand-400" />}
                <Link href="/campaigns" className="text-xs text-brand-400 hover:underline">View all</Link>
              </div>
            </div>
            
            <div className="space-y-4">
              <AnimatePresence>
                {recentCampaigns.length > 0 ? (
                  recentCampaigns.map((campaign: any, i: number) => (
                    <motion.div 
                      key={campaign.id}
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: i * 0.05 }}
                    >
                      <Link 
                        href={`/campaigns/${campaign.id}/logs`}
                        className="flex items-center gap-4 group cursor-pointer hover:bg-white/5 p-4 rounded-2xl transition-all"
                      >
                        <div className="w-10 h-10 rounded-xl flex items-center justify-center bg-brand-500/10 text-brand-400">
                          <Target className="w-5 h-5" />
                        </div>
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-semibold truncate">{campaign.campaign_name}</p>
                          <p className="text-xs text-white/40 truncate">{campaign.target_industries?.[0] || 'Target Outreach'}</p>
                        </div>
                        <span className={`px-2 py-0.5 rounded-full text-[9px] font-bold uppercase tracking-wider ${
                          campaign.status === 'running' ? 'bg-emerald-500/20 text-emerald-400' : 'bg-white/10 text-white/40'
                        }`}>
                          {campaign.status}
                        </span>
                        <ChevronRight className="w-4 h-4 text-white/10 group-hover:text-white/40 transition-colors flex-shrink-0" />
                      </Link>
                    </motion.div>
                  ))
                ) : !campaignsLoading && (
                  <div className="text-center py-10 text-white/20">
                    <p>No campaigns found.</p>
                  </div>
                )}
              </AnimatePresence>
            </div>
          </motion.div>

          {/* Pipeline Health */}
          <motion.div 
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            className="glass rounded-3xl p-8 bg-brand-600/5 border-brand-500/20"
          >
            <h2 className="text-lg font-bold mb-6">Account activity</h2>
            {statsError && <p role="alert">Could not load account activity.</p>}
            <div className="space-y-4">
              {stats.map((item: { label: string; value: string }) => (
                <div key={item.label} className="p-4 rounded-2xl bg-white/5 border border-white/5">
                  <p className="text-sm text-white/60">{item.label}</p>
                  <p className="text-xl font-bold">{item.value}</p>
                </div>
              ))}
              <p className="text-white/40">No throughput or live delivery claims.</p>
            </div>
          </motion.div>
        </div>
      </div>
    </Shell>
  );
}

export default Dashboard;
