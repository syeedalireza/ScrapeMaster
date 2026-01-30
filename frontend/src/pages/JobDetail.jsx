import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import axios from 'axios';

const JobDetail = () => {
  const { id } = useParams();
  const [job, setJob] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchJob();
  }, [id]);

  const fetchJob = async () => {
    try {
      const response = await axios.get(`/api/v1/jobs/${id}`);
      setJob(response.data);
      setLoading(false);
    } catch (error) {
      console.error('Failed to fetch job:', error);
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="text-center py-8">Loading job details...</div>;
  }

  if (!job) {
    return <div className="text-center py-8">Job not found</div>;
  }

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold text-gray-900">Job Details</h1>
      
      <div className="bg-white shadow overflow-hidden sm:rounded-lg">
        <div className="px-4 py-5 sm:px-6">
          <h3 className="text-lg leading-6 font-medium text-gray-900">
            Job Information
          </h3>
          <p className="mt-1 max-w-2xl text-sm text-gray-500">
            {job.url}
          </p>
        </div>
        <div className="border-t border-gray-200">
          <dl>
            <DetailRow label="Job ID" value={job.id} />
            <DetailRow label="Status" value={job.status} />
            <DetailRow label="Engine" value={job.engine} />
            <DetailRow label="Progress" value={`${job.progress}%`} />
            <DetailRow label="Items Scraped" value={job.items_scraped} />
            <DetailRow label="Items Failed" value={job.items_failed} />
            <DetailRow label="Created" value={new Date(job.created_at).toLocaleString()} />
            {job.completed_at && (
              <DetailRow label="Completed" value={new Date(job.completed_at).toLocaleString()} />
            )}
          </dl>
        </div>
      </div>

      {job.selectors && (
        <div className="bg-white shadow overflow-hidden sm:rounded-lg">
          <div className="px-4 py-5 sm:px-6">
            <h3 className="text-lg leading-6 font-medium text-gray-900">
              Selectors
            </h3>
          </div>
          <div className="border-t border-gray-200 px-4 py-5">
            <pre className="text-sm bg-gray-50 p-4 rounded">
              {JSON.stringify(job.selectors, null, 2)}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
};

const DetailRow = ({ label, value }) => {
  return (
    <div className="bg-gray-50 px-4 py-5 sm:grid sm:grid-cols-3 sm:gap-4 sm:px-6">
      <dt className="text-sm font-medium text-gray-500">{label}</dt>
      <dd className="mt-1 text-sm text-gray-900 sm:mt-0 sm:col-span-2">{value}</dd>
    </div>
  );
};

export default JobDetail;
