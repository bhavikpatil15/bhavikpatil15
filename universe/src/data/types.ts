export interface ContributionDay {
  date: string;
  count: number;
  level: number;
}

export interface ProjectLandmark {
  id: string;
  idx: string;
  name: string;
  commits: number;
  description: string;
  repoUrl: string;
  liveUrl: string | null;
  lat: number;
  lon: number;
  featured: boolean;
}

export interface UniverseDataset {
  username: string;
  total: number;
  activeDays: number;
  longestStreak: number;
  peakCount: number;
  peakDate: string;
  contributions: ContributionDay[];
  landmarks: ProjectLandmark[];
}

export interface HoveredTile {
  date: string;
  count: number;
  level: number;
  x: number;
  y: number;
}
