 
pragma solidity 0.8.4;

import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/math/SafeCast.sol";
import "hardhat/console.sol";
import "./lib/NativeMetaTransaction.sol";
import "./interfaces/IRCTreasury.sol";
import "./interfaces/IRCMarket.sol";
import "./interfaces/IRCOrderbook.sol";

 
 
 
contract RCOrderbook is Ownable, NativeMetaTransaction, IRCOrderbook {
    



     
    struct Bid {
        address market;
        address next;
        address prev;
        uint64 token;
        uint128 price;
        uint64 timeHeldLimit;
    }
     
    mapping(address => Bid[]) public user;
     
    mapping(address => mapping(address => mapping(uint256 => uint256)))
        public index;

     
    struct Market {
        uint64 mode;
        uint64 tokenCount;
        uint64 minimumPriceIncreasePercent;
        uint64 minimumRentalDuration;
    }
     
    mapping(address => Market) public market;
     
    mapping(address => bool) public isMarket;
     
    mapping(address => mapping(uint256 => address)) public ownerOf;

     
}