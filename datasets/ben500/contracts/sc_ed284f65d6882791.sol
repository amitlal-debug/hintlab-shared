contract BountyHunt {

     
    mapping(address => uint) public userBounties;

     
    uint public totalBountyPool;

     
    address contractOwner;

     
    modifier onlyOwner() {
        require(msg.sender == contractOwner, "Only owner can call this");
        _;
    }

     
    function claimBounty() external onlyOwner {
        uint userBalance = userBounties[msg.sender];

         
        if (msg.sender.call.value(userBalance)()) {
          totalBountyPool -= userBalance;
          userBounties[msg.sender] = 0;
        }
    }
}