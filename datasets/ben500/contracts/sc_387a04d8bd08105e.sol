contract BountyHunt {

     
    mapping(address => uint) public userBounties;

     
    uint public totalBountyPool;

     
    function claimBounty() {
        uint userBalance = userBounties[msg.sender];

        if (msg.sender.call.value(userBalance)()) {
          totalBountyPool -= userBalance;
          userBounties[msg.sender] = 0;
        }
    }
}