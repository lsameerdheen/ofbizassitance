const AGENT_DOMAINS = {
  orders: { label: 'Orders', port: 8089 },
  accounting: { label: 'Accounting', port: 8091 },
  shipment: { label: 'Shipment', port: 8092 },
  facility_inventory: { label: 'Facility & Inventory', port: 8093 },
  party: { label: 'Party', port: 8094 },
  product: { label: 'Product', port: 8095 },
  marketing: { label: 'Marketing', port: 8096 },
  humanres: { label: 'Human Resources', port: 8097 },
  content: { label: 'Content', port: 8098 },
  security: { label: 'Security', port: 8099 },
  workeffort: { label: 'Work Effort', port: 8101 },
  other: { label: 'Other', port: 8100 },
};

const QUICK_PROMPTS_BY_DOMAIN = {
  orders: [
    { label: 'Check Inventory', prompt: 'Check inventory levels and availability', icon: 'inventory' },
    { label: 'Create Sales Order', prompt: 'Create a new sales order', icon: 'order' },
    { label: 'Invoice Status', prompt: 'Check invoice status', icon: 'invoice' },
    { label: 'Customer Credit', prompt: 'Check customer credit balance', icon: 'credit' },
  ],
  accounting: [
    { label: 'Invoice Status', prompt: 'Check invoice status', icon: 'invoice' },
    { label: 'Apply Payment', prompt: 'Apply payment to invoice', icon: 'payment' },
    { label: 'GL Balance', prompt: 'Check general ledger balance', icon: 'balance' },
    { label: 'Close Period', prompt: 'Close accounting period', icon: 'close' },
  ],
  shipment: [
    { label: 'Create Shipment', prompt: 'Create a new shipment', icon: 'shipment' },
    { label: 'Create Package', prompt: 'Create a new package', icon: 'package' },
    { label: 'Confirm Delivery', prompt: 'Confirm delivery of shipment', icon: 'delivery' },
    { label: 'Close Shipment', prompt: 'Close the shipment', icon: 'close' },
    { label: 'Archive Shipment', prompt: 'Archive the shipment', icon: 'archive' },
  ],
  facility_inventory: [
    { label: 'Create Facility', prompt: 'Create a new warehouse facility', icon: 'facility' },
    { label: 'Transfer Stock', prompt: 'Transfer stock between facilities', icon: 'transfer' },
    { label: 'Physical Inventory', prompt: 'Start a physical inventory count', icon: 'inventory' },
    { label: 'Close Facility Audit', prompt: 'Close the facility audit', icon: 'close' },
  ],
  party: [
    { label: 'Create Party', prompt: 'Create a new person or organisation party', icon: 'party' },
    { label: 'Add Contact', prompt: 'Add an email, phone or address to a party', icon: 'contact' },
    { label: 'Onboard Vendor', prompt: 'Onboard a party as a supplier', icon: 'vendor' },
    { label: 'Deactivate Party', prompt: 'Deactivate a party', icon: 'close' },
  ],
  product: [
    { label: 'Create Product', prompt: 'Create a new product with its attributes', icon: 'product' },
    { label: 'Set Price', prompt: 'Create a new price for a product', icon: 'price' },
    { label: 'Map Supplier', prompt: 'Map a supplier to a product', icon: 'supplier' },
    { label: 'Discontinue Product', prompt: 'Discontinue a product', icon: 'close' },
  ],
  marketing: [
    { label: 'Create Campaign', prompt: 'Create a new marketing campaign', icon: 'campaign' },
    { label: 'Build Contact List', prompt: 'Create a contact list and add a consented party', icon: 'segment' },
    { label: 'New Opportunity', prompt: 'Create a new sales opportunity', icon: 'opportunity' },
    { label: 'Close Campaign', prompt: 'Close a marketing campaign', icon: 'close' },
  ],
  humanres: [
    { label: 'Create Employment', prompt: 'Create a new employment for an employee', icon: 'party' },
    { label: 'Performance Review', prompt: 'Create a performance review for an employee', icon: 'document' },
    { label: 'Request Leave', prompt: 'Create a leave request for an employee', icon: 'calendar' },
    { label: 'Terminate Employment', prompt: 'Terminate an employment with a termination type and reason', icon: 'close' },
  ],
  content: [
    { label: 'Create Content', prompt: 'Create a new content record', icon: 'document' },
    { label: 'Create Web Page', prompt: 'Create a web page for a web site', icon: 'page' },
    { label: 'Create Survey', prompt: 'Create a new survey with a question', icon: 'survey' },
    { label: 'Archive Content', prompt: 'Archive a content record', icon: 'archive' },
  ],
  security: [
    { label: 'Create User Login', prompt: 'Create a new user login for a party', icon: 'party' },
    { label: 'Assign Security Group', prompt: 'Assign a user login to a security group', icon: 'security' },
    { label: 'Audit Login History', prompt: 'Audit the login history for the last 30 days', icon: 'audit' },
    { label: 'Deactivate Login', prompt: 'Deactivate a user login', icon: 'close' },
  ],
  workeffort: [
    { label: 'Create Work Effort', prompt: 'Create a new work effort for a project', icon: 'order' },
    { label: 'Assign Work Effort', prompt: 'Assign a party to a work effort', icon: 'party' },
    { label: 'Log Time', prompt: 'Log time against a work effort', icon: 'calendar' },
    { label: 'Close Work Effort', prompt: 'Close a work effort', icon: 'close' },
  ],
  other: [
    { label: 'Create UOM', prompt: 'Create a new unit of measure', icon: 'product' },
    { label: 'Add Note', prompt: 'Add a note to a party record', icon: 'document' },
    { label: 'Look Up Records', prompt: 'Search the Party table for a party by ID', icon: 'search' },
    { label: 'Archive Record', prompt: 'Archive an enumeration record', icon: 'archive' },
  ],
};

export { AGENT_DOMAINS, QUICK_PROMPTS_BY_DOMAIN };
