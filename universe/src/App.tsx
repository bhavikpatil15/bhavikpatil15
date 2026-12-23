import { useState } from 'react';
import rawData from './data/universeData.json';
import type { HoveredTile, ProjectLandmark, UniverseDataset } from './data/types';
import { UniverseScene } from './components/UniverseScene';

const DATA = rawData as UniverseDataset;

export default function App() {
  const [selected, setSelected] = useState<ProjectLandmark | null>(null);
  const [hovered, setHovered] = useState<HoveredTile | null>(null);
  const [followSat, setFollowSat] = useState(false);

  return (
    <div className="universe-root">
      <UniverseScene
        data={DATA}
        selectedLandmark={selected}
        followSat={followSat}
        onSelectLandmark={setSelected}
        onToggleFollowSat={setFollowSat}
        onHoverTile={setHovered}
      />

      {/* Top Aerospace Header */}
      <div className="hud-top">
        <div className="title-block">
          <h1>CONTRIBUTION UNIVERSE</h1>
          <p>@{DATA.username} · 365 days of development</p>
        </div>

        <div style={{ display: 'flex', gap: 10 }}>
          {followSat && (
            <button type="button" className="hud-badge" onClick={() => setFollowSat(false)}>
              Exit Follow Mode
            </button>
          )}
          <a className="hud-badge" href={`https://github.com/${DATA.username}`} target="_blank" rel="noreferrer">
            <span className="live-dot" />
            GitHub Profile ↗
          </a>
        </div>
      </div>

      {/* Left Project Landmarks Navigation Rail */}
      <nav className="landmark-rail" aria-label="Project landmarks">
        {DATA.landmarks.map((lm) => (
          <button
            key={lm.id}
            type="button"
            className={`landmark-btn ${selected?.id === lm.id ? 'active' : ''}`}
            onClick={() => {
              setFollowSat(false);
              setSelected(lm);
            }}
          >
            <span className="landmark-idx">{lm.idx} /</span>
            <span className="landmark-name">{lm.name}</span>
            <span className="landmark-meta">{lm.commits} commits authored</span>
          </button>
        ))}
      </nav>

      {/* Floating Project Detail Card */}
      {selected && (
        <aside className="project-card" aria-label={selected.name}>
          <button type="button" className="close-btn" onClick={() => setSelected(null)} aria-label="Close">
            ×
          </button>
          <span className="card-eyebrow">LANDMARK {selected.idx}</span>
          <h2>{selected.name}</h2>
          <p>{selected.description}</p>
          <div className="card-stats">
            {selected.commits} commit{selected.commits !== 1 ? 's' : ''} authored by @{DATA.username}
          </div>
          <div className="card-links">
            <a href={selected.repoUrl} target="_blank" rel="noreferrer">
              Repository
            </a>
            {selected.liveUrl && (
              <a className="primary" href={selected.liveUrl} target="_blank" rel="noreferrer">
                Live Demo ↗
              </a>
            )}
          </div>
        </aside>
      )}

      {/* Tile Hover Tooltip */}
      {hovered && (
        <div className="tooltip" style={{ left: hovered.x, top: hovered.y }}>
          <div className="tt-date">{hovered.date}</div>
          <div className="tt-count">
            {hovered.count} contribution{hovered.count !== 1 ? 's' : ''}
          </div>
        </div>
      )}

      {/* Bottom Real Stats Strip */}
      <div className="hud-bottom">
        <div className="stats-strip">
          <div className="stat-item">
            <span>Total</span>
            <strong>{DATA.total}</strong>
          </div>
          <div className="stat-item">
            <span>Active Days</span>
            <strong>{DATA.activeDays}</strong>
          </div>
          <div className="stat-item">
            <span>Longest Streak</span>
            <strong>{DATA.longestStreak}d</strong>
          </div>
          <div className="stat-item peak">
            <span>Peak</span>
            <strong>{DATA.peakCount}</strong>
          </div>
        </div>
        <div className="hint-text">
          Drag to orbit · Scroll / pinch to zoom · Hover any tile
          <br />
          Click satellite to follow · Double-click to reset
        </div>
      </div>
    </div>
  );
}
