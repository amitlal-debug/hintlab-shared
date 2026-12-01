 
pragma solidity ^0.8.0;

contract CrowdfundingPlatform {
    struct Campaign {
        string name;
        address owner;
        uint256 goal;
        uint256 fundsRaised;
        uint256 deadline;
        bool completed;
    }

    Campaign[] public campaigns;
    mapping(uint256 => mapping(address => uint256)) public contributions;

    function createCampaign(string memory name, uint256 goal, uint256 duration) external {
        require(goal > 0, "Goal must be greater than zero");
        campaigns.push(Campaign({
            name: name,
            owner: msg.sender,
            goal: goal,
            fundsRaised: 0,
            deadline: block.timestamp + duration,
            completed: false
        }));
    }

    function contribute(uint256 campaignId) external payable {
        require(campaignId < campaigns.length, "Invalid campaign ID");
        Campaign storage campaign = campaigns[campaignId];
        require(block.timestamp < campaign.deadline, "Campaign has ended");
        require(msg.value > 0, "Contribution must be greater than zero");

        campaign.fundsRaised += msg.value;
        contributions[campaignId][msg.sender] += msg.value;
    }

    function withdrawFunds(uint256 campaignId) external {
        require(campaignId < campaigns.length, "Invalid campaign ID");
        Campaign storage campaign = campaigns[campaignId];
        require(msg.sender == campaign.owner, "Only the campaign owner can withdraw funds");
        require(campaign.fundsRaised >= campaign.goal, "Goal not reached");
        require(!campaign.completed, "Funds already withdrawn");

        campaign.completed = true;
        payable(msg.sender).transfer(campaign.fundsRaised);
    }

    function getCampaign(uint256 campaignId) external view returns (Campaign memory) {
        require(campaignId < campaigns.length, "Invalid campaign ID");
        return campaigns[campaignId];
    }
}