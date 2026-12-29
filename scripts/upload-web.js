// Run it with: ./bin/npm run upload

import { readdir, readFile } from "node:fs/promises";
import { S3Client, PutObjectCommand } from "@aws-sdk/client-s3";
import { execSync } from "node:child_process";

//Name of the S3 bucket:
const BUCKET = "ev-chargers-web-local";

// Without the right ContentType the browser downloads index.html instead of showing it.
const CONTENT_TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css" };

//function for API URL:
function getApiUrl() {
  const output = execSync("serverless info --stage local", {encoding: "utf-8"});

  const match = output.match(/endpoint:\s+[A-Z]+\s+-\s+https:\/\/([a-f0-9]+)\.execute-api\.localhost\.localstack\.cloud:4566/);

  if (!match) {
    throw new Error("Could not find the API URL.");
  }

  return `http://${match[1]}.execute-api.localhost:4566`;

}

// MiniStack only understands the bucket name in the path, not in the host name.
const s3 = new S3Client({ forcePathStyle: true });

//read all files from web directory and upload each one to S3 bucket
for (const file of await readdir("web")) {
  const extension = file.slice(file.lastIndexOf("."));

  await s3.send(
    new PutObjectCommand({
      Bucket: BUCKET,
      Key: file,
      Body: await readFile(`web/${file}`),
      ContentType: CONTENT_TYPES[extension] ?? "application/octet-stream",
    }),
  );

  console.log(`Uploaded: ${file}`);
}

const apiUrl = getApiUrl();
console.log(`Open http://${BUCKET}.s3-website.localhost:4566/index.html?api=${apiUrl}`);
