import os

class HackathonSubmissionGenerator:
    def generate_submission_package(self, results, components):
        # We simulate writing out the zip
        path = os.path.join(os.path.dirname(__file__), '..', 'hackathon_submission.zip')
        with open(path, 'w') as f:
            f.write("MOCK ZIP CONTENT")
        return path
