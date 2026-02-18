import React, { useState, useEffect } from 'react';
import './index.css';

const CONNECTORS = [
  { id: 'aws_s3', name: 'AWS S3', icon: '☁️', color: 'aws' },
  { id: 'azure_blob', name: 'Azure Blob', icon: '💎', color: 'azure' },
  { id: 'sharepoint', name: 'SharePoint', icon: '📂', color: 'sharepoint' },
  { id: 'databricks_volume', name: 'Databricks', icon: '🧱', color: 'databricks' },
];

function App() {
  const [selectedConnector, setSelectedConnector] = useState(null);
  const [metadata, setMetadata] = useState([]);
  const [loading, setLoading] = useState(false);
  const [filter, setFilter] = useState('');
  const [searchTerm, setSearchTerm] = useState('');

  const fetchMetadata = async (connector, forceRefresh = false) => {
    setLoading(true);
    try {
      const url = connector
        ? `http://localhost:8000/metadata?connector=${connector}&refresh=${forceRefresh}`
        : `http://localhost:8000/metadata?refresh=${forceRefresh}`;
      const response = await fetch(url);
      const data = await response.json();
      setMetadata(data);
    } catch (error) {
      console.error('Error fetching metadata:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMetadata();
  }, []);

  const handleConnectorClick = (id) => {
    const newConnector = selectedConnector === id ? null : id;
    setSelectedConnector(newConnector);
    fetchMetadata(newConnector);
  };

  const filteredMetadata = metadata.filter(item => {
    const matchesSearch = item.path.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesConnector = !selectedConnector || item.source === selectedConnector;

    let matchesFilter = true;
    if (selectedConnector && filter) {
      // If a specific bucket/container/volume is selected, ensuring only items strictly within it are shown
      // We match if the item path starts with the selected filter path
      matchesFilter = item.path.startsWith(filter);
    }

    return matchesSearch && matchesConnector && matchesFilter;
  });

  return (
    <div className="app-container">
      <header>
        <h1>Cloud Explorer</h1>
        <p className="subtitle">Unified metadata view for your multi-cloud storage</p>
      </header>

      <div className="connector-grid">
        {CONNECTORS.map((c) => (
          <div
            key={c.id}
            className={`connector-card ${selectedConnector === c.id ? 'active' : ''}`}
            onClick={() => handleConnectorClick(c.id)}
          >
            <div className="icon">{c.icon}</div>
            <h3>{c.name}</h3>
            <p className="subtitle">View all resources</p>
          </div>
        ))}
      </div>

      <div className="filter-section">
        <div className="filter-group">
          <div className="input-group">
            <label>Search Metadata</label>
            <input
              type="text"
              placeholder="Search by path or filename..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>
          {selectedConnector && (
            <div className="input-group">
              <label>Filter by {selectedConnector === 'aws_s3' ? 'Bucket' : selectedConnector === 'azure_blob' ? 'Storage Account' : selectedConnector === 'databricks_volume' ? 'Volume' : 'Object'}</label>
              <select
                value={filter}
                onChange={(e) => setFilter(e.target.value)}
                className="filter-select"
              >
                <option value="">All</option>
                {/* Dynamically populate options based on connector type */}
                {metadata
                  .filter(item => {
                    if (selectedConnector === 'aws_s3') return item.type === 'bucket';
                    if (selectedConnector === 'azure_blob') return item.type === 'storage_account';
                    if (selectedConnector === 'databricks_volume') return item.type === 'databricks_volume_resource';
                    return false;
                  })
                  .map(item => (
                    <option key={item.path} value={item.path}>
                      {item.path.split('/').pop() || item.path}
                    </option>
                  ))}
              </select>
            </div>
          )}
          <button className="btn" onClick={() => fetchMetadata(selectedConnector, true)}>
            Refresh Data
          </button>
        </div>
      </div>

      <div className="json-container">
        {loading ? (
          <div className="loader">
            <div className="spinner"></div>
          </div>
        ) : (
          <pre dangerouslySetInnerHTML={{
            __html: syntaxHighlight(filteredMetadata)
          }} />
        )}
        {!loading && filteredMetadata.length === 0 && (
          <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)' }}>
            No metadata found matching your filters.
          </div>
        )}
      </div>
    </div>
  );
}

// Simple JSON syntax highlighter
function syntaxHighlight(json) {
  if (typeof json !== 'string') {
    json = JSON.stringify(json, undefined, 2);
  }
  json = json.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  return json.replace(/("(\\u[a-zA-Z0-9]{4}|\\[^u]|[^\\"])*"(\s*:)?|\b(true|false|null)\b|-?\d+(?:\.\d*)?(?:[eE][+\-]?\d+)?)/g, function (match) {
    let cls = 'json-number';
    if (/^"/.test(match)) {
      if (/:$/.test(match)) {
        cls = 'json-key';
      } else {
        cls = 'json-string';
      }
    } else if (/true|false/.test(match)) {
      cls = 'json-boolean';
    } else if (/null/.test(match)) {
      cls = 'json-null';
    }
    return '<span class="' + cls + '">' + match + '</span>';
  });
}

export default App;
