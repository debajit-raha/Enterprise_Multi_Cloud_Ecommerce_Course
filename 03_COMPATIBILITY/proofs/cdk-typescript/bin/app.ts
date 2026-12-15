import * as cdk from 'aws-cdk-lib';
import * as s3 from 'aws-cdk-lib/aws-s3';

const app = new cdk.App();
const stack = new cdk.Stack(app, 'ProofStack');
new s3.Bucket(stack, 'ProofBucket', {
  removalPolicy: cdk.RemovalPolicy.DESTROY,
});
app.synth();
