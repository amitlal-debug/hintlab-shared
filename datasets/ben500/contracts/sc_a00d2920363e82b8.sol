 
pragma solidity 0.8.4;

import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/math/SafeCast.sol";

contract RCMarket {
    mapping(address => uint256) public exitedTimestamp;

    function exit(uint256 tokenId) external {
        exitedTimestamp[msg.sender] = block.timestamp;

         
    }

    function newRental(uint256 price) external {
        require(exitedTimestamp[msg.sender] != block.timestamp, "Cannot re-enter in the same block");

         
    }
}