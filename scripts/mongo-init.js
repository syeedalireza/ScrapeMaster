// MongoDB initialization script
// This script runs on first container startup

// Switch to the scrapemaster database
db = db.getSiblingDB('scrapemaster');

// Create collections with schema validation
db.createCollection('scraped_data', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['job_id', 'url', 'scraped_at', 'data'],
            properties: {
                job_id: {
                    bsonType: 'string',
                    description: 'Job ID that created this record'
                },
                url: {
                    bsonType: 'string',
                    description: 'Source URL'
                },
                scraped_at: {
                    bsonType: 'date',
                    description: 'Timestamp of scraping'
                },
                data: {
                    bsonType: 'object',
                    description: 'Extracted data'
                },
                metadata: {
                    bsonType: 'object',
                    description: 'Additional metadata'
                }
            }
        }
    }
});

db.createCollection('proxy_health', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['proxy_url', 'last_check', 'status'],
            properties: {
                proxy_url: {
                    bsonType: 'string',
                    description: 'Proxy address'
                },
                last_check: {
                    bsonType: 'date',
                    description: 'Last health check timestamp'
                },
                status: {
                    enum: ['active', 'inactive', 'banned'],
                    description: 'Proxy status'
                },
                success_rate: {
                    bsonType: 'double',
                    minimum: 0,
                    maximum: 1
                }
            }
        }
    }
});

// Create indexes for performance
db.scraped_data.createIndex({ job_id: 1 });
db.scraped_data.createIndex({ url: 1 });
db.scraped_data.createIndex({ scraped_at: -1 });
db.scraped_data.createIndex({ 'metadata.domain': 1 });

db.proxy_health.createIndex({ proxy_url: 1 }, { unique: true });
db.proxy_health.createIndex({ last_check: -1 });
db.proxy_health.createIndex({ status: 1 });

print('MongoDB initialization completed successfully');
