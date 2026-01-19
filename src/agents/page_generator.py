"""Essential Pages Generator for Phase 2: Fix Critical Issues"""

from typing import Dict, Any
from ..wordpress_client import WordPressClient
from ..config import config

class PageGenerator:
    """Generates essential pages required for AdSense approval"""

    def __init__(self, wp_client: WordPressClient):
        self.wp_client = wp_client

    def generate_all_required_pages(self) -> Dict[str, Any]:
        """Generate all required pages for AdSense"""
        results = {
            'created_pages': [],
            'existing_pages': [],
            'errors': []
        }

        # Get existing pages
        existing_pages = self.wp_client.get_pages()
        existing_titles = [page['title']['rendered'].lower() for page in existing_pages]

        # Generate each required page
        for page_name in config.REQUIRED_PAGES:
            try:
                # Check if page already exists
                if any(page_name.lower() in title for title in existing_titles):
                    results['existing_pages'].append(page_name)
                    continue

                # Generate page content
                content = self._generate_page_content(page_name)

                # Create page
                page = self.wp_client.create_page(
                    title=page_name,
                    content=content,
                    status='publish'
                )

                results['created_pages'].append({
                    'title': page_name,
                    'id': page['id'],
                    'url': page['link']
                })

            except Exception as e:
                results['errors'].append({
                    'page': page_name,
                    'error': str(e)
                })

        return results

    def _generate_page_content(self, page_name: str) -> str:
        """Generate content for a specific page"""
        site_name = config.SITE_NAME
        site_url = config.WORDPRESS_URL

        templates = {
            'About Us': f"""
<h2>Welcome to {site_name}</h2>

<p>{site_name} is your trusted resource for budgerigar care, training, and health information. We are passionate about helping budgie owners provide the best possible care for their feathered friends.</p>

<h2>Our Mission</h2>

<p>Our mission is to provide accurate, helpful, and comprehensive information about budgie care. Whether you're a first-time budgie owner or an experienced bird enthusiast, we're here to help you create a happy, healthy environment for your budgerigar.</p>

<h2>What We Offer</h2>

<ul>
<li>Expert advice on budgie nutrition and diet</li>
<li>Comprehensive guides on budgie training and behavior</li>
<li>Health and wellness information</li>
<li>Tips for creating the perfect budgie habitat</li>
<li>Information on budgie breeding and care</li>
</ul>

<h2>Our Commitment</h2>

<p>We are committed to providing well-researched, accurate information to help you make informed decisions about your budgie's care. All our content is created with the welfare of budgies in mind.</p>

<h2>Connect With Us</h2>

<p>We love hearing from our readers! If you have questions or suggestions, please visit our <a href="/contact">Contact page</a>.</p>

<p><strong>Disclaimer:</strong> While we strive to provide accurate information, {site_name} is not a substitute for professional veterinary advice. Always consult with a qualified avian veterinarian for specific health concerns.</p>
""",

            'Contact': f"""
<h2>Get in Touch</h2>

<p>We'd love to hear from you! Whether you have questions about budgie care, suggestions for new content, or just want to share your budgie stories, we're here to help.</p>

<h2>Email Us</h2>

<p>For general inquiries, please email us at: contact@{site_name.lower().replace(' ', '')}.com</p>

<h2>Response Time</h2>

<p>We typically respond to inquiries within 24-48 hours during business days. Please note that we receive a high volume of emails, so we appreciate your patience.</p>

<h2>Before You Contact Us</h2>

<p>Please check our existing articles and guides first - you may find the answer to your question already covered on our site. Use the search function at the top of the page to find relevant content.</p>

<h2>Emergency Situations</h2>

<p><strong>Important:</strong> If your budgie is experiencing a medical emergency, please contact your avian veterinarian immediately. We cannot provide emergency medical advice through email.</p>

<h2>Social Media</h2>

<p>Follow us on social media for daily budgie tips, photos, and community discussions:</p>

<ul>
<li>Facebook: @{site_name.replace(' ', '')}</li>
<li>Instagram: @{site_name.replace(' ', '')}</li>
<li>Twitter: @{site_name.replace(' ', '')}</li>
</ul>

<p>We look forward to connecting with you!</p>
""",

            'Privacy Policy': f"""
<h2>Privacy Policy for {site_name}</h2>

<p><strong>Effective Date:</strong> {self._get_current_date()}</p>

<p>At {site_name}, accessible from {site_url}, one of our main priorities is the privacy of our visitors. This Privacy Policy document contains types of information that is collected and recorded by {site_name} and how we use it.</p>

<h2>Information We Collect</h2>

<p>The personal information that you are asked to provide, and the reasons why you are asked to provide it, will be made clear to you at the point we ask you to provide your personal information.</p>

<p>When you visit our website, we may collect certain information automatically, including:</p>

<ul>
<li>Your IP address</li>
<li>Browser type and version</li>
<li>Pages you visit on our site</li>
<li>Time and date of your visit</li>
<li>Time spent on pages</li>
<li>Referring website addresses</li>
</ul>

<h2>How We Use Your Information</h2>

<p>We use the information we collect in various ways, including to:</p>

<ul>
<li>Provide, operate, and maintain our website</li>
<li>Improve, personalize, and expand our website</li>
<li>Understand and analyze how you use our website</li>
<li>Develop new products, services, features, and functionality</li>
<li>Communicate with you for customer service and updates</li>
<li>Send you emails (with your consent)</li>
<li>Find and prevent fraud</li>
</ul>

<h2>Cookies and Web Beacons</h2>

<p>Like most websites, {site_name} uses cookies. Cookies are small text files that are stored on your device to help us improve your experience. You can choose to disable cookies through your browser settings, but this may affect your ability to use certain features of our site.</p>

<h2>Advertising Partners</h2>

<p>{site_name} may use third-party advertising partners, including Google AdSense, to serve ads when you visit our website. These partners may use cookies and web beacons to collect information about your visits to this and other websites in order to provide advertisements about goods and services of interest to you.</p>

<h2>Third Party Privacy Policies</h2>

<p>{site_name}'s Privacy Policy does not apply to other advertisers or websites. We advise you to consult the respective Privacy Policies of these third-party ad servers for more detailed information.</p>

<h2>GDPR Data Protection Rights</h2>

<p>If you are a resident of the European Economic Area (EEA), you have certain data protection rights. We aim to take reasonable steps to allow you to correct, amend, delete, or limit the use of your Personal Data.</p>

<h2>Children's Information</h2>

<p>Another priority is protecting children while using the internet. We encourage parents and guardians to observe, participate in, and monitor their online activity. {site_name} does not knowingly collect any Personal Identifiable Information from children under the age of 13.</p>

<h2>Changes to This Privacy Policy</h2>

<p>We may update our Privacy Policy from time to time. We will notify you of any changes by posting the new Privacy Policy on this page.</p>

<h2>Contact Us</h2>

<p>If you have any questions about this Privacy Policy, please contact us through our <a href="/contact">Contact page</a>.</p>
""",

            'Terms of Service': f"""
<h2>Terms of Service for {site_name}</h2>

<p><strong>Effective Date:</strong> {self._get_current_date()}</p>

<h2>Agreement to Terms</h2>

<p>By accessing and using {site_name}, you accept and agree to be bound by the terms and provision of this agreement.</p>

<h2>Use License</h2>

<p>Permission is granted to temporarily download one copy of the materials (information or software) on {site_name} for personal, non-commercial transitory viewing only. This is the grant of a license, not a transfer of title, and under this license you may not:</p>

<ul>
<li>Modify or copy the materials</li>
<li>Use the materials for any commercial purpose or for any public display</li>
<li>Attempt to decompile or reverse engineer any software contained on {site_name}</li>
<li>Remove any copyright or other proprietary notations from the materials</li>
<li>Transfer the materials to another person or "mirror" the materials on any other server</li>
</ul>

<h2>Disclaimer</h2>

<p>The materials on {site_name} are provided on an 'as is' basis. {site_name} makes no warranties, expressed or implied, and hereby disclaims and negates all other warranties including, without limitation, implied warranties or conditions of merchantability, fitness for a particular purpose, or non-infringement of intellectual property or other violation of rights.</p>

<p><strong>Medical Disclaimer:</strong> The information provided on {site_name} is for educational and informational purposes only and is not intended as a substitute for professional veterinary advice, diagnosis, or treatment. Always seek the advice of your veterinarian or other qualified animal health provider with any questions you may have regarding your budgie's health.</p>

<h2>Limitations</h2>

<p>In no event shall {site_name} or its suppliers be liable for any damages (including, without limitation, damages for loss of data or profit, or due to business interruption) arising out of the use or inability to use the materials on {site_name}, even if {site_name} or a {site_name} authorized representative has been notified orally or in writing of the possibility of such damage.</p>

<h2>Accuracy of Materials</h2>

<p>The materials appearing on {site_name} could include technical, typographical, or photographic errors. {site_name} does not warrant that any of the materials on its website are accurate, complete, or current. {site_name} may make changes to the materials contained on its website at any time without notice.</p>

<h2>Links</h2>

<p>{site_name} has not reviewed all of the sites linked to its website and is not responsible for the contents of any such linked site. The inclusion of any link does not imply endorsement by {site_name} of the site. Use of any such linked website is at the user's own risk.</p>

<h2>Affiliate Disclosure</h2>

<p>{site_name} may contain affiliate links. This means that we may receive a small commission (at no extra cost to you) if you make a purchase through these links. We only recommend products and services that we believe will add value to our readers.</p>

<h2>Modifications</h2>

<p>{site_name} may revise these terms of service at any time without notice. By using this website, you are agreeing to be bound by the then-current version of these terms of service.</p>

<h2>Governing Law</h2>

<p>These terms and conditions are governed by and construed in accordance with the laws and you irrevocably submit to the exclusive jurisdiction of the courts in that location.</p>

<h2>Contact Information</h2>

<p>If you have any questions about these Terms of Service, please contact us through our <a href="/contact">Contact page</a>.</p>
""",

            'Disclaimer': f"""
<h2>Disclaimer for {site_name}</h2>

<p><strong>Last Updated:</strong> {self._get_current_date()}</p>

<h2>General Disclaimer</h2>

<p>The information provided by {site_name} is for general informational purposes only. All information on the site is provided in good faith, however, we make no representation or warranty of any kind, express or implied, regarding the accuracy, adequacy, validity, reliability, availability, or completeness of any information on the site.</p>

<h2>Professional Veterinary Disclaimer</h2>

<p><strong>Important:</strong> {site_name} is not a substitute for professional veterinary advice, diagnosis, or treatment. The content on this website is for informational and educational purposes only and should not be considered medical advice.</p>

<p>Always seek the advice of a qualified avian veterinarian or other qualified animal health provider with any questions you may have regarding your budgie's health or medical condition. Never disregard professional veterinary advice or delay in seeking it because of something you have read on {site_name}.</p>

<h2>No Veterinarian-Client Relationship</h2>

<p>The use of the information provided on {site_name} does not create a veterinarian-client relationship between you and {site_name}. You should not rely on the information on this website as an alternative to professional veterinary advice.</p>

<h2>Emergency Situations</h2>

<p>If you think your budgie may have a medical emergency, call your veterinarian or an emergency animal hospital immediately. {site_name} does not recommend or endorse any specific tests, veterinarians, products, procedures, opinions, or other information that may be mentioned on the site.</p>

<h2>External Links Disclaimer</h2>

<p>{site_name} may contain links to external websites that are not provided or maintained by or in any way affiliated with {site_name}. Please note that {site_name} does not guarantee the accuracy, relevance, timeliness, or completeness of any information on these external websites.</p>

<h2>Affiliate Links Disclaimer</h2>

<p>{site_name} may contain affiliate links to products or services. This means that we may earn a commission if you click on these links and make a purchase, at no additional cost to you.</p>

<p>We only recommend products or services that we believe will provide value to our readers. However, we are not responsible for the quality, safety, or performance of products purchased through affiliate links.</p>

<p>Our affiliate relationships do not influence our editorial content or recommendations. All opinions expressed on {site_name} are our own.</p>

<h2>Testimonials Disclaimer</h2>

<p>Any testimonials or experiences shared on {site_name} are individual results and experiences that may not reflect the typical user's experience. Your results may vary.</p>

<h2>Errors and Omissions Disclaimer</h2>

<p>While we strive to provide accurate and up-to-date information, {site_name} makes no representations or warranties of any kind about the completeness, accuracy, reliability, suitability, or availability of the information, products, services, or related graphics contained on the website.</p>

<h2>Fair Use Disclaimer</h2>

<p>{site_name} may use copyrighted material that has not always been specifically authorized by the copyright owner. We believe this constitutes a 'fair use' of any such copyrighted material as provided for in section 107 of the US Copyright Law.</p>

<p>If you wish to use copyrighted material from this site for purposes that go beyond fair use, you must obtain permission from the copyright owner.</p>

<h2>Content Disclaimer</h2>

<p>The views and opinions expressed on {site_name} are those of the authors and do not necessarily reflect the official policy or position of any other agency, organization, employer, or company.</p>

<h2>Changes to This Disclaimer</h2>

<p>{site_name} reserves the right to make changes to this disclaimer at any time without notice. By using this website, you agree to the current version of this disclaimer.</p>

<h2>Contact Us</h2>

<p>If you have any questions about this disclaimer, please contact us through our <a href="/contact">Contact page</a>.</p>
"""
        }

        return templates.get(page_name, self._generate_generic_page(page_name))

    def _generate_generic_page(self, page_name: str) -> str:
        """Generate a generic page if no specific template exists"""
        return f"""
<h2>{page_name}</h2>

<p>This is the {page_name} page for {config.SITE_NAME}.</p>

<p>Content coming soon.</p>
"""

    def _get_current_date(self) -> str:
        """Get current date in readable format"""
        from datetime import datetime
        return datetime.now().strftime("%B %d, %Y")

    def improve_site_navigation(self) -> Dict[str, Any]:
        """Improve site navigation structure"""
        results = {
            'actions_taken': [],
            'recommendations': []
        }

        # Add recommendations for navigation improvements
        results['recommendations'].append(
            "Ensure all required pages are linked in the main navigation menu"
        )
        results['recommendations'].append(
            "Add a footer menu with links to Privacy Policy, Terms, and Disclaimer"
        )
        results['recommendations'].append(
            "Consider adding breadcrumbs to improve user navigation"
        )

        results['actions_taken'].append(
            "Essential pages created - add these to your site menu manually"
        )

        return results
