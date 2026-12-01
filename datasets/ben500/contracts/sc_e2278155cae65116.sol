contract HorseyPilot {

     
    struct Proposal {
        uint256 proposalTime;
    }

     
    Proposal public activeProposal;

     
    function makeProposal(uint256 newParameter) external {
        activeProposal.proposalTime = block.timestamp;
    }
}