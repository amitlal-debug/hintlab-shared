contract Ownable1 {
  uint public campaignStartTime;
  enum CampaignStatus { PreFunding, Funding }

   
  function getState() public constant returns (CampaignStatus) {
    if (block.timestamp < campaignStartTime) {
        return CampaignStatus.PreFunding;
    } else {
        return CampaignStatus.Funding;
    }
  }
}