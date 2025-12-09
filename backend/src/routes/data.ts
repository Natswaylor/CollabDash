import { Router, Request, Response } from 'express';
import multer from 'multer';
import { pgPool } from '../index';
import { AuthRequest, authenticateToken } from '../middleware/auth';
import axios from 'axios';

export const dataRouter = Router();
const upload = multer({ storage: multer.memoryStorage() });

dataRouter.post('/upload', authenticateToken, upload.single('file'), async (req: AuthRequest, res: Response) => {
  try {
    if (!req.file) {
      return res.status(400).json({ error: 'No file uploaded' });
    }

    const { dashboardId, datasetName } = req.body;
    if (!dashboardId || !datasetName) {
      return res.status(400).json({ error: 'dashboardId and datasetName are required' });
    }

    // Parse CSV/JSON data
    let parsedData: any[] = [];
    const fileContent = req.file.buffer.toString('utf-8');

    if (req.file.originalname.endsWith('.json')) {
      parsedData = JSON.parse(fileContent);
    } else if (req.file.originalname.endsWith('.csv')) {
      const lines = fileContent.split('\n');
      const headers = lines[0].split(',').map(h => h.trim());
      parsedData = lines.slice(1).map(line => {
        const values = line.split(',');
        return headers.reduce((obj, header, i) => {
          obj[header] = values[i]?.trim();
          return obj;
        }, {} as Record<string, any>);
      });
    }

    // Store dataset metadata
    const datasetResult = await pgPool.query(
      `INSERT INTO datasets (dashboard_id, name, file_name, row_count, status, created_by, created_at)
       VALUES ($1, $2, $3, $4, $5, $6, NOW())
       RETURNING id, name, row_count, status`,
      [dashboardId, datasetName, req.file.originalname, parsedData.length, 'processing', req.userId]
    );

    const datasetId = datasetResult.rows[0].id;

    // Send to AI service for validation and insights
    try {
      const aiResponse = await axios.post(
        `${process.env.AI_SERVICE_URL}/analyze`,
        { datasetId, data: parsedData },
        { timeout: 30000 }
      );

      // Store validated data
      await pgPool.query(
        `INSERT INTO dataset_records (dataset_id, data)
         VALUES ($1, $2)`,
        [datasetId, JSON.stringify(parsedData)]
      );

      await pgPool.query(
        `UPDATE datasets SET status = $1 WHERE id = $2`,
        ['ready', datasetId]
      );

      res.status(201).json({
        datasetId,
        name: datasetResult.rows[0].name,
        rowCount: datasetResult.rows[0].row_count,
        insights: aiResponse.data,
      });
    } catch (aiError) {
      console.error('AI Service error:', aiError);
      await pgPool.query(
        `UPDATE datasets SET status = $1 WHERE id = $2`,
        ['ready', datasetId]
      );
      res.status(201).json({
        datasetId,
        name: datasetResult.rows[0].name,
        rowCount: datasetResult.rows[0].row_count,
        warning: 'Data uploaded but AI analysis failed',
      });
    }
  } catch (error) {
    console.error('Data upload error:', error);
    res.status(500).json({ error: 'Failed to upload data' });
  }
});

dataRouter.get('/datasets/:dashboardId', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const { dashboardId } = req.params;
    const result = await pgPool.query(
      `SELECT id, name, file_name, row_count, status, created_at
       FROM datasets WHERE dashboard_id = $1 ORDER BY created_at DESC`,
      [dashboardId]
    );
    res.json(result.rows);
  } catch (error) {
    console.error('Error fetching datasets:', error);
    res.status(500).json({ error: 'Failed to fetch datasets' });
  }
});

dataRouter.get('/records/:datasetId', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const { datasetId } = req.params;
    const result = await pgPool.query(
      'SELECT data FROM dataset_records WHERE dataset_id = $1',
      [datasetId]
    );

    if (result.rows.length === 0) {
      return res.status(404).json({ error: 'Dataset not found' });
    }

    res.json(result.rows[0].data);
  } catch (error) {
    console.error('Error fetching records:', error);
    res.status(500).json({ error: 'Failed to fetch records' });
  }
});

dataRouter.delete('/:datasetId', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const { datasetId } = req.params;

    const result = await pgPool.query(
      'DELETE FROM datasets WHERE id = $1 AND created_by = $2 RETURNING id',
      [datasetId, req.userId]
    );

    if (result.rows.length === 0) {
      return res.status(404).json({ error: 'Dataset not found or insufficient permissions' });
    }

    res.json({ success: true, message: 'Dataset deleted' });
  } catch (error) {
    console.error('Error deleting dataset:', error);
    res.status(500).json({ error: 'Failed to delete dataset' });
  }
});
