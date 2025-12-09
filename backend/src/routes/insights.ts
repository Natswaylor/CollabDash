import { Router, Response } from 'express';
import axios from 'axios';
import { pgPool } from '../index';
import { AuthRequest, authenticateToken } from '../middleware/auth';

export const insightsRouter = Router();

insightsRouter.post('/analyze/:datasetId', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const { datasetId } = req.params;
    const { analysisType } = req.body;

    // Fetch dataset
    const datasetResult = await pgPool.query(
      'SELECT data FROM dataset_records WHERE dataset_id = $1',
      [datasetId]
    );

    if (datasetResult.rows.length === 0) {
      return res.status(404).json({ error: 'Dataset not found' });
    }

    const data = datasetResult.rows[0].data;

    try {
      const aiResponse = await axios.post(
        `${process.env.AI_SERVICE_URL}/detect-anomalies`,
        { data, analysisType: analysisType || 'anomaly_detection' },
        { timeout: 60000 }
      );

      // Store insights
      await pgPool.query(
        `INSERT INTO dataset_insights (dataset_id, insight_type, insights_data, created_at)
         VALUES ($1, $2, $3, NOW())`,
        [datasetId, analysisType || 'anomaly_detection', JSON.stringify(aiResponse.data)]
      );

      res.json(aiResponse.data);
    } catch (aiError: any) {
      console.error('AI Service error:', aiError.message);
      res.status(502).json({ error: 'AI Service unavailable', details: aiError.message });
    }
  } catch (error) {
    console.error('Insight analysis error:', error);
    res.status(500).json({ error: 'Failed to analyze insights' });
  }
});

insightsRouter.get('/:datasetId', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const { datasetId } = req.params;

    const result = await pgPool.query(
      `SELECT id, insight_type, insights_data, created_at
       FROM dataset_insights WHERE dataset_id = $1 ORDER BY created_at DESC`,
      [datasetId]
    );

    res.json(result.rows);
  } catch (error) {
    console.error('Error fetching insights:', error);
    res.status(500).json({ error: 'Failed to fetch insights' });
  }
});
