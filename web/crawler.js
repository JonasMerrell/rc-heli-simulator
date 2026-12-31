// The owner's 1/24 rock crawler, built from their photos: sage green pickup cab with a white roof, a
// caged bed with the LiPo in it, solid axles on polished links, and LGRP Swamp King M/T tyres
// (64 x 24.5 mm, which set the scale for everything else). It is the pickup in trucks.js as it comes.
import { buildTruck } from './trucks.js';

export const buildCrawler = (dirt) => buildTruck('pickup', {}, dirt);
